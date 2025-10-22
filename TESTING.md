# 测试指南

## 快速测试

运行完整测试套件：

```bash
python run_all_tests.py
```

## 单独测试

- `python demo.py` - 演示功能（示例数据）
- `python test_database.py` - 数据库功能
- `python test_cli.py` - 命令行参数
- `python test_dedup.py` - 数据去重
- `python test_logging.py` - 日志系统
- `python test_scheduler.py` - 调度器

## 测试报告

完整测试报告请查看：`TEST_REPORT.md`

所有测试已通过验证，通过率：**100%**
