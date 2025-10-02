# Website Testing Agent 🤖

An intelligent, AI-powered agent for automated website testing that learns and adapts to your testing needs.

## ✨ Features

- 🎯 **Autonomous Goal Setting**: AI analyzes websites and sets intelligent testing priorities
- 🔍 **Comprehensive Testing**: Links, forms, images, responsiveness, accessibility
- 🧠 **Learning Capability**: Improves from feedback and past test results
- 📊 **Detailed Reports**: JSON reports with actionable insights
- 🚀 **GitHub Actions Ready**: Automated scheduled testing

## 🚀 Quick Start

### Installation

\`\`\`bash
git clone https://github.com/madhulikamitra/website-testing-agent.git
cd website-testing-agent
pip install -r requirements.txt
playwright install chromium
\`\`\`

### Basic Usage

\`\`\`python
from src.agent import WebsiteTestingAgent

agent = WebsiteTestingAgent(url="https://example.com")
results = await agent.run_tests()
\`\`\`

### With AI Features (Optional)

\`\`\`bash
export OPENAI_API_KEY="your-key-here"
python examples/bsm_example.py
\`\`\`

## 📋 Requirements

- Python 3.8+
- Playwright
- OpenAI API key (optional, for AI features)

## 🤖 GitHub Actions Setup

1. Add your OpenAI API key to repository secrets
2. Enable GitHub Actions
3. Tests run automatically on schedule or manually

## 📊 Example Output

\`\`\`json
{
  "test": "Link Testing",
  "status": "PASS",
  "total_links": 45,
  "success_rate": "95.6%"
}
\`\`\`

## 🧪 Running Tests

\`\`\`bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_agent.py
\`\`\`

## 📖 Documentation

See [USAGE.md](./USAGE.md) for detailed documentation.

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](./CONTRIBUTING.md)

## 📄 License

MIT License - see [LICENSE](./LICENSE)

## 🙏 Acknowledgments

Built as a learning project exploring agentic AI for website testing.