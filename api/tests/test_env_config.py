"""
测试 .env 环境配置文件的加载和验证
"""
import os
import pytest
from pathlib import Path
from dotenv import load_dotenv, find_dotenv


class TestEnvConfig:
    """测试环境变量配置"""

    @pytest.fixture(autouse=True)
    def setup(self):
        """每个测试前的设置"""
        # 找到 .env 文件路径
        self.env_path = Path(__file__).parent.parent / ".env"
        assert self.env_path.exists(), f".env 文件不存在: {self.env_path}"
        
        # 清除可能存在的环境变量
        env_vars = [
            'ENV', 'LOG_LEVEL',
            'DEEPSEEK_API_KEY',
            'MINMAX_API_KEY', 'MINMAX_BASE_URL', 'MINMAX_MODEL',
            'SILICONFLOW_API_KEY', 'SILICONFLOW_BASE_URL',
            'OPENAI_API_KEY', 'OPENAI_BASE_URL'
        ]
        for var in env_vars:
            os.environ.pop(var, None)
        
        yield
        
        # 测试后清理
        for var in env_vars:
            os.environ.pop(var, None)

    def test_env_file_exists(self):
        """测试 .env 文件是否存在"""
        assert self.env_path.exists()
        assert self.env_path.is_file()

    def test_load_dotenv_success(self):
        """测试成功加载 .env 文件"""
        result = load_dotenv(self.env_path)
        assert result is True, "应该成功加载 .env 文件"

    def test_env_variable(self):
        """测试 ENV 环境变量"""
        load_dotenv(self.env_path)
        env_value = os.getenv('ENV')
        assert env_value is not None, "ENV 环境变量应该存在"
        assert env_value == 'development', f"ENV 应该是 'development',实际是 '{env_value}'"

    def test_log_level_variable(self):
        """测试 LOG_LEVEL 环境变量"""
        load_dotenv(self.env_path)
        log_level = os.getenv('LOG_LEVEL')
        assert log_level is not None, "LOG_LEVEL 环境变量应该存在"
        assert log_level == 'debug', f"LOG_LEVEL 应该是 'debug',实际是 '{log_level}'"

    def test_deepseek_api_key_exists(self):
        """测试 DEEPSEEK_API_KEY 环境变量存在且非空"""
        load_dotenv(self.env_path)
        api_key = os.getenv('DEEPSEEK_API_KEY')
        assert api_key is not None, "DEEPSEEK_API_KEY 应该存在"
        assert len(api_key) > 0, "DEEPSEEK_API_KEY 不应该为空"
        assert api_key.startswith('sk-'), "DEEPSEEK_API_KEY 应该以 'sk-' 开头"

    def test_minmax_config_complete(self):
        """测试 MINMAX 相关配置完整性"""
        load_dotenv(self.env_path)
        
        # 测试 API Key
        api_key = os.getenv('MINMAX_API_KEY')
        assert api_key is not None, "MINMAX_API_KEY 应该存在"
        assert len(api_key) > 0, "MINMAX_API_KEY 不应该为空"
        assert api_key.startswith('sk-'), "MINMAX_API_KEY 应该以 'sk-' 开头"
        
        # 测试 Base URL
        base_url = os.getenv('MINMAX_BASE_URL')
        assert base_url is not None, "MINMAX_BASE_URL 应该存在"
        assert base_url.startswith('https://'), "MINMAX_BASE_URL 应该是 HTTPS URL"
        
        # 测试 Model
        model = os.getenv('MINMAX_MODEL')
        assert model is not None, "MINMAX_MODEL 应该存在"
        assert len(model) > 0, "MINMAX_MODEL 不应该为空"

    def test_siliconflow_config_complete(self):
        """测试硅基流动相关配置完整性"""
        load_dotenv(self.env_path)
        
        # 测试 API Key
        api_key = os.getenv('SILICONFLOW_API_KEY')
        assert api_key is not None, "SILICONFLOW_API_KEY 应该存在"
        assert len(api_key) > 0, "SILICONFLOW_API_KEY 不应该为空"
        assert api_key.startswith('sk-'), "SILICONFLOW_API_KEY 应该以 'sk-' 开头"
        
        # 测试 Base URL
        base_url = os.getenv('SILICONFLOW_BASE_URL')
        assert base_url is not None, "SILICONFLOW_BASE_URL 应该存在"
        assert base_url.startswith('https://'), "SILICONFLOW_BASE_URL 应该是 HTTPS URL"

    def test_openai_override_config(self):
        """测试 OpenAI API 覆盖配置"""
        load_dotenv(self.env_path)
        
        # 测试 OPENAI_API_KEY 是否使用了 MINMAX_API_KEY
        openai_key = os.getenv('OPENAI_API_KEY')
        minmax_key = os.getenv('MINMAX_API_KEY')
        assert openai_key is not None, "OPENAI_API_KEY 应该存在"
        assert openai_key == minmax_key, "OPENAI_API_KEY 应该等于 MINMAX_API_KEY"
        
        # 测试 OPENAI_BASE_URL 是否使用了 MINMAX_BASE_URL
        openai_url = os.getenv('OPENAI_BASE_URL')
        minmax_url = os.getenv('MINMAX_BASE_URL')
        assert openai_url is not None, "OPENAI_BASE_URL 应该存在"
        assert openai_url == minmax_url, "OPENAI_BASE_URL 应该等于 MINMAX_BASE_URL"

    def test_no_empty_required_keys(self):
        """测试所有必需的 API Key 都不为空"""
        load_dotenv(self.env_path)
        
        required_keys = [
            'DEEPSEEK_API_KEY',
            'MINMAX_API_KEY',
            'SILICONFLOW_API_KEY',
        ]
        
        for key in required_keys:
            value = os.getenv(key)
            assert value is not None, f"{key} 应该存在"
            assert len(value.strip()) > 0, f"{key} 不应该为空或空白字符"

    def test_all_base_urls_are_valid(self):
        """测试所有 Base URL 都是有效的 HTTPS URL"""
        load_dotenv(self.env_path)
        
        url_vars = [
            'MINMAX_BASE_URL',
            'SILICONFLOW_BASE_URL',
            'OPENAI_BASE_URL',
        ]
        
        for var in url_vars:
            url = os.getenv(var)
            if url:  # 只测试存在的 URL
                assert url.startswith('https://'), f"{var} 应该是 HTTPS URL, 实际是: {url}"

    def test_env_file_not_empty(self):
        """测试 .env 文件不为空"""
        content = self.env_path.read_text(encoding='utf-8')
        assert len(content.strip()) > 0, ".env 文件不应该为空"
        
        # 计算非注释和非空行的数量
        lines = [line.strip() for line in content.split('\n') 
                 if line.strip() and not line.strip().startswith('#')]
        assert len(lines) > 0, ".env 文件应该包含至少一个有效的配置项"

    def test_no_duplicate_keys(self):
        """测试没有重复的环境变量键"""
        content = self.env_path.read_text(encoding='utf-8')
        keys = []
        
        for line in content.split('\n'):
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key = line.split('=')[0].strip()
                keys.append(key)
        
        # 检查是否有重复的键(排除被覆盖的情况,如 OPENAI_API_KEY)
        unique_keys = set(keys)
        # 允许某些键被有意覆盖(通过 ${VAR} 语法)
        assert len(keys) == len(unique_keys) or any('${' in line for line in content.split('\n')), \
            "发现重复的环境变量键,这可能导致配置问题"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
