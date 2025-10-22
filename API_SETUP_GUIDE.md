# Product Hunt API 设置指南

本指南将帮助你获取 Product Hunt API 凭证，以便使用本爬虫程序。

## 为什么需要 API？

Product Hunt 网站有严格的反爬虫保护机制，直接爬取网页会遇到 403 Forbidden 错误。使用官方 API 是获取数据的可靠方式。

## API 限制

根据 Product Hunt 的使用条款：
- **免费使用**：可以用于个人项目和研究
- **商业使用**：需要联系 Product Hunt 团队获得授权 (hello@producthunt.com)
- **请求限制**：API 有请求频率限制，但对于每天抓取一次的使用场景完全足够

## 获取 API 凭证步骤

### 1. 注册/登录 Product Hunt

访问 [Product Hunt](https://www.producthunt.com/) 并注册账号（如果还没有）。

### 2. 访问 API 文档

访问 [Product Hunt API 文档](https://api.producthunt.com/v2/docs)

### 3. 创建应用

1. 点击页面上的 "Create an app" 或类似按钮
2. 填写应用信息：
   - **App Name**: 例如 "Product Hunt Crawler"
   - **Description**: 简单描述应用用途
   - **Redirect URI**: 对于本项目，可以填写 `http://localhost`（OAuth 不需要）

### 4. 获取凭证

创建应用后，你会看到：
- **API Key (Client ID)**: 一串字母数字组合
- **API Secret (Client Secret)**: 另一串字母数字组合

**重要**：请妥善保管这些凭证，不要分享给他人或提交到公开的代码仓库。

### 5. 配置程序

将凭证添加到项目的 `.env` 文件中：

```bash
# 复制示例文件
cp .env.example .env

# 编辑 .env 文件
nano .env  # 或使用其他编辑器
```

在 `.env` 文件中填入你的凭证：

```env
PRODUCT_HUNT_API_KEY=your_actual_api_key_here
PRODUCT_HUNT_API_SECRET=your_actual_api_secret_here

DATABASE_PATH=data/products.db
SCHEDULE_HOUR=9
SCHEDULE_MINUTE=0
LOG_LEVEL=INFO
```

### 6. 测试 API

运行程序测试 API 是否正常工作：

```bash
python main.py --once
```

如果配置正确，你会看到类似以下的输出：

```
2025-10-22 09:00:00 - __main__ - INFO - Initializing Product Hunt Crawler...
2025-10-22 09:00:00 - src.database - INFO - Database initialized at data/products.db
2025-10-22 09:00:00 - __main__ - INFO - Fetching top 10 products for 2025-10-22...
2025-10-22 09:00:00 - src.crawler - INFO - Using API method
2025-10-22 09:00:00 - src.crawler - INFO - Successfully obtained API access token
2025-10-22 09:00:01 - src.crawler - INFO - Fetched 10 products via API for 2025-10-22
...
```

## API 使用的优势

相比网页抓取，使用 API 有以下优势：

1. **稳定性**：不会被反爬虫机制阻止
2. **数据完整性**：可以获取完整的产品信息（包括详细描述）
3. **性能**：响应速度快，数据结构清晰
4. **合规性**：符合 Product Hunt 的使用条款

## 常见问题

### Q: API 请求失败，返回 401 Unauthorized

**A**: 请检查：
- API Key 和 API Secret 是否正确复制
- `.env` 文件格式是否正确（没有多余的空格或引号）
- 凭证是否已过期或被撤销

### Q: API 返回 429 Too Many Requests

**A**: 你的请求过于频繁。Product Hunt API 有请求限制。解决方法：
- 减少请求频率
- 使用定时任务（每天运行一次）而不是频繁测试
- 等待一段时间后再尝试

### Q: 能否不使用 API？

**A**: 技术上可以尝试以下替代方案：
1. 使用浏览器自动化工具（如 Selenium 或 Playwright）模拟真实浏览器
2. 使用代理和更复杂的反反爬虫技术
3. 寻找 Product Hunt 的 RSS feed 或其他公开数据源

但这些方法都比使用官方 API 更复杂且不可靠。

### Q: API 可以获取历史数据吗？

**A**: 可以！程序支持通过 `--date` 参数获取指定日期的数据：

```bash
python main.py --once --date 2025-10-15
```

API 可以查询历史数据，但具体能查询多久以前的数据取决于 Product Hunt 的限制。

## 安全建议

1. **永远不要提交 `.env` 文件到 Git**：项目已经在 `.gitignore` 中排除了 `.env` 文件
2. **使用环境变量**：在生产环境中，使用系统环境变量而不是 `.env` 文件
3. **定期轮换凭证**：定期更新 API 凭证以提高安全性
4. **限制访问**：如果在服务器上运行，确保只有授权用户可以访问配置文件

## 获取帮助

如果遇到问题：
1. 查看 [Product Hunt API 文档](https://api.producthunt.com/v2/docs)
2. 检查程序日志中的错误信息
3. 在本项目的 GitHub Issues 中提问
4. 联系 Product Hunt 支持团队

## 参考资源

- [Product Hunt API 文档](https://api.producthunt.com/v2/docs)
- [Product Hunt API GraphQL Explorer](https://api.producthunt.com/v2/api/graphql)
- [Product Hunt 开发者社区](https://www.producthunt.com/topics/api-1)
