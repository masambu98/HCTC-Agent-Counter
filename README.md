# WhatsApp Agent Counter System

## 🎯 **System Overview**
Real-time agent message tracking system that captures data across multiple platforms and generates comprehensive Excel reports.

## ✨ **Features**
- **Real-time Data Capture**: Monitors keystrokes to detect ^INITIALS pattern
- **Multi-Platform Support**: WhatsApp, Facebook, Twitter, Gmail, Instagram, LinkedIn
- **Automatic Report Generation**: Creates Excel reports with individual agent sheets
- **Contact Detection**: Automatically captures contact names and phone numbers
- **Platform Detection**: Identifies which platform agents are using
- **Enhanced Detection**: Detects messages sent via:
  - **Typing + ENTER**: Traditional method
  - **Typing + Send Button**: Mouse click detection
  - **Copy-Paste**: Clipboard monitoring for copied text with ^INITIALS

## 🚀 **Quick Start**

### **Method 1: Double-click to run**
1. Double-click `run_agent_counter.bat`
2. Follow the on-screen instructions
3. Start typing messages ending with ^INITIALS

### **Method 2: Command line**
```bash
python whatsapp_agent_counter.py
```

## 📊 **How It Works**

### **Agent Workflow:**
1. Open any supported platform (WhatsApp, Facebook, etc.)
2. Click on a conversation
3. Type your message ending with ^INITIALS (e.g., "Hello customer ^AM")
4. Send the message using any method:
   - **Press ENTER** to send and count
   - **Click Send button** to send and count
   - **Copy-paste text with ^INITIALS** to count
5. Press ESC to save and exit

### **Supported Platforms:**
- WhatsApp Web
- Facebook Messenger
- Twitter/X
- Gmail
- Instagram
- LinkedIn

## 📁 **File Structure**
```
whatsapp-agent-counter-system/
├── whatsapp_agent_counter.py    # Main application
├── run_agent_counter.bat        # Windows batch file to run
├── requirements.txt             # Python dependencies
├── setup_reportbon.bat          # Setup script
├── README.md                    # This file
└── agent_reports/               # Generated Excel reports
    └── agent_report.xlsx        # Main report file
```

## 📈 **Report Output**
The system generates Excel reports with:
- **Dashboard Sheet**: Combined view of all agents
- **Individual Agent Sheets**: Per-agent detailed reports
- **Summary Sheet**: Platform distribution and totals

## ⚙️ **Configuration**
- **Agent Initials**: Automatically detected from ^INITIALS pattern
- **Report Location**: `agent_reports/agent_report.xlsx`
- **Platform Detection**: Automatic based on browser window titles

## 🔧 **Requirements**
- Python 3.7+
- Windows OS
- Required packages: keyboard, pandas, openpyxl, pyautogui, pyperclip, win32gui

## 📝 **Usage Notes**
- Messages ending with ^INITIALS are counted when:
  - You press ENTER to send
  - You click the Send button
  - You copy-paste text with ^INITIALS
- Reports are automatically saved after each message
- System runs in background - agents won't notice it
- Press ESC to save and exit safely

## 🆘 **Troubleshooting**
- If packages are missing, the system will auto-install them
- Make sure to run as administrator if needed
- Check that the agent_reports folder exists and is writable

---
**System Status**: Ready for use
**Last Updated**: September 2025
