import json
import sys
import tempfile


import dotenv
import keyboard
import numpy as np
import sounddevice as sd
import soundfile as sf
from openai import OpenAI

dotenv.load_dotenv()

base_url = "https://api.siliconflow.cn"
api_key = "sk-yhovseceuuwovgmlfqwhhnpfkhffbfcahnlhrttukfemdzsv"

def calculate(expression: str) -> str:
    """一个简单的计算器, 可以计算简单的数学表达式"""
    try:
        result = eval(expression)
        return json.dumps({"result": result})
    except Exception as e:
        return json.dumps({"error": f"计算错误: {str(e)}"})



class ReActAgent:
    def __init__(self):
        self.client = OpenAI()
        self.messages = [
            {
                "role": "system",
                "content": "你是一个强大的聊天机器人,请根据用户的提问进行答复,如果需要调用工具请直接调用",
            },
        ]
        self.model = "MiniMax-M2.7"
        self.available_tools = {"calculate": calculate}
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "calculate",
                    "description": "一个简单的计算器, 可以计算简单的数学表达式",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "expression": {
                                "type": "string",
                                "description": "要计算的数学表达式",
                            }
                        },
                        "required": ["expression"], 
                    }
                }

            }
        ]
        
    def process_query(self, query: str) -> str:
        """处理用户的查询, 并调用工具"""
        self.messages.append({"role": "user", "content": query})

        # 调用模型发起请求
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.messages,
            tools=self.tools,
        )

        print(response)
        print("=" * 80)
        
        # 获取响应消息+工具响应
        response_message = response.choices[0].message
        tool_calls = response_message.tool_calls

        # 将模型第一次回复添加到历史消息中
        self.messages.append(response_message.model_dump())
        # 判断是否执行工具调用
        if tool_calls:

            # 循环执行工具调用
            for tool_call in tool_calls:
                print("Tool Call: ", tool_call.function.name)
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)
                function_to_call = self.available_tools[tool_name]

                # 调用工具
                result = function_to_call(**tool_args)
                print(f"Tool [{tool_name}] result: {result}")

                # 将工具结果添加到历史消息中
                self.messages.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": tool_name,
                    "content": result,
                })

            # 再次调用模型, 让它基于工具调用的结果生成最终回复内容
            second_response = self.client.chat.completions.create(
                model=self.model,
                messages=self.messages,
                tools=self.tools,
                tool_choice="none",
            )

            self.messages.append(second_response.choices[0].message.model_dump())
            return "Assistant: " + second_response.choices[0].message.content
        else:
            return "Assistant: " + response.choices[0].message.content


    def chat_loop(self):
        """运行循环对话"""
        while True:
            try:
                # 获取用户的输入
                # query = input("\nQuery: ").strip()
                query = self.speech_to_text().strip()
                print(f"\nQuery: {query}")
                if query.lower() == "quit":
                    break

                # 获取Agent的输出并播放语音
                answer = self.process_query(query)
                print(answer)

                self.text_to_speech(answer)

            except Exception as e:
                print(f"\nError: {str(e)}")
    
    @classmethod
    def speech_to_text(cls) -> str:
        """根据语音信息获取文本的输入内容"""
        samplerate = 16000
        channels = 1
        recording = []
        is_recording = False

        print("按空格开始录音,再按一次空格停止录音...")


        def callback(indata, frames, time, status):
            if status:
                print(f"Warning: {status}", file=sys.stderr)
            if is_recording:
                recording.append(indata.copy())

        # 等待第一次空格: 开始录音
        keyboard.wait("space")
        
        # 在按下空格后才创建音频流
        stream = sd.InputStream(
            samplerate=samplerate,
            channels=channels,
            callback=callback,
        )
        stream.start()
        
        is_recording = True
        print("开始录音... 再按一次空格停止录音...")

        # 等待第二次空格: 停止录音
        keyboard.wait("space")
        is_recording = False
        stream.stop()
        stream.close()
        print("录音结束")


        # 把片段拼接成一个 numpy 数组
        if not recording:
            print("没有录音片段")
            return ""

        audio_data = np.concatenate(recording, axis=0)

        # 保存到临时文件
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmpfile:
            sf.write(tmpfile.name, audio_data, samplerate)
            audio_path = tmpfile.name

        # 调用 OpenAI API 语音转文本
        with open(audio_path, "rb") as audio_file:
            client = OpenAI(base_url=base_url, api_key=api_key)
            transcript = client.audio.transcriptions.create(model="TeleAI/TeleSpeechASR", file=audio_file)

        return transcript.text


    @classmethod
    def text_to_speech(cls, text: str) -> None:
        # 调用 OpenAI API 生成语音
        client = OpenAI(base_url=base_url, api_key=api_key)
        response = client.audio.speeches.create(
            model="TeleAI/TeleSpeechTS",
            input=text,
            voice="TeleAI/TeleSpeechTS:alex",
            response_format="wav"
        )

        # 保存临时文件
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(response.read())
            audio_path = f.name

        # 播放语音
        data, samplerate = sf.read(audio_path)
        sd.play(data, samplerate)
        sd.wait() # 等待播放完毕

if __name__ == "__main__":
    ReActAgent().chat_loop()
    
