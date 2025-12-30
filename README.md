# GTA Utils by CNS

A utility application for Grand Theft Auto V with various automation and customization features.

<img width="802" height="652" alt="image" src="https://github.com/user-attachments/assets/072d0fe4-7294-4ddd-82be-1a73f7592645" />
<img width="802" height="652" alt="image" src="https://github.com/user-attachments/assets/a93a86f8-9b58-4407-b270-9bff9ace5e07" />
<img width="802" height="652" alt="image" src="https://github.com/user-attachments/assets/1f7a6d60-b5e8-4d13-be28-ab6c75668790" />


## Version

Current Version: 1.0.0

## Requirements

- Windows OS (uses Windows-specific APIs)
- Python 3.7 or higher

## Installation

1. Clone or download this repository

2. Create a virtual environment (recommended):
```bash
python -m venv .venv
```

3. Activate the virtual environment:
```bash
# Windows
.venv\Scripts\activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

## Dependencies

- **PyQt5**: GUI framework for the application interface
- **pynput**: Keyboard and mouse input control
- **pygame**: Crosshair overlay rendering
- **pywin32**: Windows API integration
- **psutil**: Process monitoring and management
- **pyautogui**: Additional automation features

## Usage

Run the application:
```bash
python main.py
```

### Configuration

The application saves settings automatically to `settings.json`. You can customize:
- Hotkey bindings
- Macro delays and counts
- Crosshair appearance

## License

All rights reserved.

## Disclaimer

Use at your own risk. I am not responsible for any consequences of using this software, including but not limited to game bans or violations of terms of service. You should be fine using it at this moment, but there could be updates to BattlEye in the future so keep this in mind.
