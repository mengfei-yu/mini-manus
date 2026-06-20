import time

def make_coffee(customer: str) -> None:
    print(f"开始为 {customer} 煮咖啡...")
    time.sleep(5) # 模拟耗时的I/O操作
    print(f"{customer} 的咖啡好了")

def main_sync(): 
    start_time = time.time()
    make_coffee("顾客A")
    make_coffee("顾客B")
    end_time = time.time()
    print(f"同步方式总耗时: {end_time - start_time:.2f}秒")

if __name__ == "__main__":
    main_sync()