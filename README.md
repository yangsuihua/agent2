# 🤖 DeepSeek Chat Client

A robust, single-file chat application built with Streamlit for testing the DeepSeek API with persistent storage and streaming responses.

## ✨ Features

### 📱 Three-Column Layout
- **Left Sidebar**: Chat history management and session switching
- **Main Area**: Interactive chat interface with streaming responses
- **Right Sidebar**: Configuration panel for API settings and model selection

### 💾 Persistent Storage
- All chat sessions saved to `session.json`
- Automatic loading on app restart
- Each session stores its own configuration

### 🎯 Key Capabilities
- **New Chat**: Start fresh conversations with one click
- **Session History**: Browse and switch between past conversations
- **Configuration Binding**: Each chat remembers its API settings, system prompt, and model
- **Real-time Streaming**: Typewriter effect for AI responses
- **Model Discovery**: Fetch available models directly from the API
- **Session Management**: Delete unwanted sessions

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Steps

1. **Clone or download this repository**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

## 🎮 Usage

### Starting the Application

Run the following command in your terminal:

```bash
streamlit run app.py
```

The app will automatically open in your default web browser at `http://localhost:8501`

### First-Time Setup

1. **Enter API Credentials** (Right Sidebar):
   - Set your API Base URL (default: `https://api.deepseek.com`)
   - Enter your DeepSeek API Key

2. **Fetch Models**:
   - Click the "🔄 Fetch Models" button
   - Select your preferred model from the dropdown

3. **Customize System Prompt** (Optional):
   - Modify the system prompt to set the AI's behavior
   - Default: "You are a helpful AI assistant."

4. **Start Chatting**:
   - Type your message in the chat input at the bottom
   - Press Enter to send
   - Watch the AI response stream in real-time

### Managing Sessions

- **Create New Chat**: Click "➕ New Chat" in the left sidebar
- **Switch Sessions**: Click on any session in the history list
- **Delete Session**: Use the "🗑️ Delete Session" button (requires at least 2 sessions)

### Configuration Persistence

Each chat session remembers:
- API Base URL
- API Key
- System Prompt
- Selected Model

When you switch between sessions, the configuration automatically updates to match that session's settings.

## 📁 File Structure

```
chat_bot/
├── app.py              # Main application file
├── requirements.txt    # Python dependencies
├── README.md          # This file
└── session.json       # Auto-generated storage file
```

## 🔧 Configuration

### API Settings

**DeepSeek API**:
- Base URL: `https://api.deepseek.com`
- Get your API key from: [DeepSeek Platform](https://platform.deepseek.com)

**Compatible APIs**:
This client works with any OpenAI-compatible API. Just change the base URL:
- OpenAI: `https://api.openai.com/v1`
- Local models: `http://localhost:1234/v1`
- Other providers: Check their documentation

### System Prompts

Customize the AI's behavior with system prompts:
- **Default**: "You are a helpful AI assistant."
- **Code Helper**: "You are an expert programmer who provides clear, concise code examples."
- **Creative Writer**: "You are a creative writer who crafts engaging stories and content."

## 🎨 Features in Detail

### Streaming Responses
- Real-time token-by-token display
- Smooth typewriter effect
- Immediate feedback

### Session Management
- Unique UUID for each session
- Timestamp-based titles
- Automatic title generation from first message

### Data Persistence
- JSON-based storage
- UTF-8 encoding for international characters
- Automatic save on every change

## 🐛 Troubleshooting

### Common Issues

**"Error fetching models"**:
- Verify your API key is correct
- Check your internet connection
- Ensure the API base URL is valid

**"Please enter your API Key"**:
- Configure the API key in the right sidebar
- Make sure it's saved (the app auto-saves)

**Session not loading**:
- Check if `session.json` exists and is valid JSON
- Delete `session.json` to reset (will lose history)

**Streaming not working**:
- Ensure you're using `openai>=1.0.0`
- Check if the selected model supports streaming

## 📝 Notes

- The app auto-saves after every message
- Sessions are stored locally in `session.json`
- No data is sent anywhere except to your configured API endpoint
- The app requires an active internet connection to communicate with the API

## 🔒 Security

- API keys are stored locally in `session.json`
- Use password-type input for API key entry
- Consider encrypting `session.json` for production use
- Never commit `session.json` to version control

## 📄 License

This project is provided as-is for testing and development purposes.

## 🤝 Contributing

Feel free to modify and enhance this application for your needs!

---

**Enjoy chatting with DeepSeek! 🚀**
