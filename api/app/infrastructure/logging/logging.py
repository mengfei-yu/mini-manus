import logging
import sys

from core.config import get_settings


def setup_logging():
    """
    配置项目的日志系统,涵盖日志等级,输出格式,输出渠道等
    """
    # 获取项目配置
    settings = get_settings()

    # 获取根日志处理器
    root_logger = logging.getLogger()

    # 清除已有的handlers, 避免uvicorn的dictConfig重配置后产生冲突或重复
    root_logger.handlers.clear()

    # 设置根日志处理器等级
    log_level = settings.log_level.upper()
    root_logger.setLevel(log_level)

    # 日志输出格式定义
    """
    logging.Formatter() - 创建一个日志格式化器对象

        格式字符串中的占位符：

        %(asctime)s - 日志记录的时间戳
        %(levelname)s - 日志级别（如 DEBUG、INFO、WARNING、ERROR、CRITICAL）
        %(name)s - 日志器的名称（通常是模块名）
        %(funcName)s - 调用日志的函数名
        %(lineno)d - 调用日志的代码行号
        %(process)d - 进程ID
        %(processName)s - 进程名称
        %(message)s - 实际的日志消息内容
        
        
        datefmt="%Y-%m-%d %H:%M:%S" - 定义时间戳的显示格式
            %Y - 四位年份
            %m - 两位月份
            %d - 两位日期
            %H - 24小时制的小时
            %M - 分钟
            %S - 秒

        [2026-04-21 17:12:07] INFO [app.api.user.get_user:45] [PID:12345.MainProcess] 用户信息获取成功
    """
    log_formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s [%(name)s.%(funcName)s:%(lineno)d] [PID:%(process)d.%(processName)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # 创建控制台日志输出处理器(使用stderr, stderr在python中始终无缓冲, Docker中更可靠)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(log_formatter)
    console_handler.setLevel(log_level)

    # 控制台日志处理器添加到根日志处理器中
    root_logger.addHandler(console_handler)

    root_logger.info("日志系统初始化完成")


    