# 🔒 HashText-Hider

<div align="center">

![Python Version](https://img.shields.io/badge/python-3.6+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey)

**Hide secret messages inside PNG images using LSB Steganography**

</div>

---

## 📌 About

HashText-Hider is a powerful steganography tool that allows you to hide secret text messages inside PNG images using **Least Significant Bit (LSB)** encoding. The changes are imperceptible to the human eye, making it perfect for covert communication.

### 🎯 Key Features

- **✅ Simple Interactive Menu** - No need to remember complex commands
- **🔐 Password Protection** - Optional encryption using PBKDF2-SHA256
- **📊 Image Analysis** - Detect if images contain hidden data
- **💾 Save Extracted Messages** - Export hidden content to files
- **🖥️ Cross-Platform** - Works on Linux, macOS, and Windows
- **🎨 Color Output** - Beautiful terminal interface

---

## 🚀 Installation

### Prerequisites
- Python 3.6 or higher
- pip (Python package manager)

### Quick Install

```bash
# Clone the repository
git clone https://github.com/yourusername/hashtext-hider.git
cd hashtext-hider

# Install required dependency
pip install Pillow

# Run the tool
python3 hashtext-hider.py
```

## One-Line Commands

```bash
# Linux/macOS
pip install Pillow && python3 hashtext-hider.py

# Windows
pip install Pillow && python hashtext-hider.py
```

---

## 📖 Usage

Simply run the script and follow the interactive menu:

```bash
python3 hashtext-hider.py
```

### Main Menu Options

```text
┌─────────────────────────────────────────┐
│           MAIN MENU                     │
├─────────────────────────────────────────┤
│  1. Embed                               │
│     Hide a message inside an image      │
│  2. Extract                             │
│     Extract a hidden message            │
│  3. Analyze                             │
│     Analyze image for hidden data       │
│  0. Exit                                │
└─────────────────────────────────────────┘
```

---

## 📝 Embedding a Message

1. Select option 1  
2. Enter the path to your PNG image  
3. Type/paste your secret message (Ctrl+D or Ctrl+Z to finish)  
4. Specify output image name  
5. Choose password protection (optional)  
6. Done! 🎉  

---

## 🔓 Extracting a Message

1. Select option 2  
2. Enter the path to the image with hidden message  
3. Enter password if the message was protected  
4. View your extracted message  
5. Optionally save to a file  

---

## 🔍 Analyzing an Image

1. Select option 3  
2. Enter the path to the image  
3. View detailed analysis including:

- LSB bit distribution
- Hidden data detection
- Capacity usage statistics

---

## 💡 Examples

### Basic Usage

```bash
$ python3 hashtext-hider.py

╔══════════════════════════════════════════╗
║         Embed Message Wizard            ║
╚══════════════════════════════════════════╝

📁 Enter input image path: cat.png
📁 Enter output image path: cat_secret.png

🔐 Do you want to password protect the message? (y/n): n

⏳ Processing...

✅ Message hidden successfully!
```

### With Password Protection

```bash
🔐 Do you want to password protect the message? (y/n): y
  Enter password: ******
  Confirm password: ******

🔐 Encryption enabled
✅ Message hidden successfully!
```

### Extracting with Password

```bash
🔐 Was the message password protected? (y/n): y
  Enter password: ******

✅ Message extracted successfully!

📨 Message:
┌────────────────────────────────────────────────────────────┐
│ Secret API Key: sk-1234567890                              │
└────────────────────────────────────────────────────────────┘

💾 Save message to file? (y/n): y
  Enter filename: api_key.txt
✅ Message saved to api_key.txt
```

---

## 🔒 Security

### Encryption Details

When password protection is enabled, HashText-Hider uses:

- PBKDF2-SHA256 key derivation (100,000 iterations)
- XOR stream cipher for encryption
- Random salt (16 bytes) per embedding

### ⚠️ Important Notes

- PNG format is required for lossless steganography
- Maximum capacity: ~width × height × 3 ÷ 8 bytes (minus header)
- Password-protected messages cannot be extracted without the correct password
- Always keep backup copies of original images

---

## 🛠️ Technical Details

### How LSB Steganography Works

```text
Original Pixel:    10110101 (181)
                    ↓
Modified Pixel:    10110100 (180)  ← Only LSB changed
                    ↑
Hidden Data Bit:   0
```

Each color channel (R, G, B) stores one bit of your secret message. The change is invisible to the human eye!

### File Structure

```text
┌─────────────────────────────────────────┐
│  Header (9 bytes)                       │
│  ├─ Magic: "STEG1" (5 bytes)           │
│  └─ Length: payload size (4 bytes)     │
├─────────────────────────────────────────┤
│  Payload                                │
│  ├─ Salt (16 bytes, if encrypted)      │
│  └─ Encrypted/Plain data               │
└─────────────────────────────────────────┘
```

---

## 📊 Performance

| Image Size | Pixels | Max Capacity | Typical Message |
|------------|--------|---------------|-----------------|
| 800×600 | 480,000 | ~180 KB | Whole chapter |
| 1920×1080 | 2M | ~777 KB | Short story |
| 3840×2160 | 8.3M | ~3 MB | Entire document |

---

## ❓ FAQ

### Q: Can I use JPEG images?
A: Not recommended. JPEG compression destroys LSB data. Use PNG only.

### Q: Will the image quality degrade?
A: No! LSB changes are imperceptible to human eyes.

### Q: Can someone detect hidden messages?
A: Statistical analysis might reveal anomalies, but the human eye cannot see them.

### Q: What happens if I forget the password?
A: The message cannot be recovered. Password protection is irreversible.

### Q: Can I hide files other than text?
A: This version supports text messages only. File support coming soon!

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Development Setup

```bash
git clone https://github.com/yourusername/hashtext-hider.git
cd hashtext-hider
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- PIL/Pillow library for image processing
- The steganography community for LSB techniques
- All contributors and users

---

## 📧 Contact

GitHub Issues: Report a bug

Security Issues: Please report privately via email

---

<div align="center">

Made with ❤️ for privacy and security

⭐ Star this repo if you find it useful!

</div>
