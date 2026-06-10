# 🛡️ AI差评回复客服神器

> 小商家最头疼回复差评——写太假被吐槽，写太随意又得罪人。  
> 粘贴差评 → 分析情绪和诉求 → 一键生成3种风格回复！

## ✨ 功能特点

- 📊 **智能分析**：自动识别情绪强度、核心诉求、关键词
- 💬 **3种回复风格**：诚恳型 / 专业型 / 幽默化解型
- 🏪 **多平台支持**：美团 / 淘宝 / 大众点评 / 通用
- 📱 **移动端适配**：随时随地回复差评
- 🚀 **批量处理**：一次处理多条差评
- 🎯 **字数可控**：自由调节回复长度

## 🚀 快速开始

### 安装

```bash
pip install -e .
```

### 命令行使用

```bash
# 分析差评
review analyze -t '菜太咸了，服务态度也差'

# 生成回复
review generate -t '菜太咸了' --style sincere

# 批量处理
review batch -f reviews.txt

# 启动Web服务
review serve --port 8080
```

### Web界面

启动服务后访问 `http://localhost:8080`，即可使用可视化界面。

## 📁 项目结构

```
bad-review-reply-generator/
├── review_reply/
│   ├── analyzer.py          # 差评分析器
│   ├── reply_generator.py   # 回复生成器
│   ├── sentiment.py         # 情绪词库
│   ├── server.py            # Web服务
│   ├── cli.py               # CLI接口
│   └── templates/           # 回复模板
├── web/
│   └── index.html           # 前端界面
├── tests/
└── examples/
```

## 🔧 API接口

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/analyze` | POST | 分析差评 |
| `/api/generate` | POST | 生成回复 |
| `/api/batch` | POST | 批量处理 |

### 示例请求

```bash
curl -X POST http://localhost:8080/api/generate \
  -H "Content-Type: application/json" \
  -d '{"text": "菜太咸了", "platform": "美团"}'
```

## 📝 回复风格

| 风格 | 特点 | 适用场景 |
|------|------|----------|
| 🙏 诚恳型 | 道歉+承认问题+改进承诺+补偿方案 | 严重差评 |
| 👔 专业型 | 感谢反馈+解释原因+解决方案+邀请再次体验 | 一般差评 |
| 😄 幽默化解型 | 自嘲+轻松化解+承诺改进 | 轻微差评 |

## 📜 License

MIT
