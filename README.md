# StudentSnipe - Terminal-based Student Info Collector

[![Status](https://img.shields.io/badge/Status-Archived-red)]()
[![Python](https://img.shields.io/badge/Python-3.6%2B-blue?logo=python)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-informational)]()
[![License](https://img.shields.io/badge/License-MIT-success)]()
[![Views](https://komarev.com/ghpvc/?username=davizofficial&repo=StudentSnipe&label=Repository%20Views&color=blue)](https://github.com/davizofficial/StudentSnipe)

> [!WARNING]
> **This project has been archived and is no longer maintained.**
>
> **Reason:** The PDDIKTI backend endpoint used by this tool (`https://api-pddikti.kemdiktisaintek.go.id/pencarian/mhs/...`) has been decommissioned and now returns **HTTP 404 Not Found**.
>
> **Background & Policy Context:**
> Under **Kemdiktisaintek** (Pusdatin PDDIKTI), public access to student records has been tightened for cybersecurity, personal data protection (UU PDP), and anti-scraping compliance:
> - Unauthenticated public API endpoints previously used by community wrappers (`pddiktipy` / unofficial endpoints) are no longer openly accessible, and the web portal enforces bot mitigation (such as Cloudflare Turnstile / reCAPTCHA verification) as well as stricter query requirements.
> - Programmatic access to PDDIKTI data (`by API`) is now restricted to official institutional requests with a formal cooperation agreement (PKS / NDA) through Pusdatin Kemdiktisaintek (`pusdatin@kemdiktisaintek.go.id`).
> - For manual student data verification, please use the official PDDIKTI portal directly at [pddikti.kemdiktisaintek.go.id](https://pddikti.kemdiktisaintek.go.id/).

## Legal and Ethical Disclaimer

This tool is developed solely for educational and research purposes.
All data processed and displayed is publicly available from the official PDDIKTI platform (https://pddikti.kemdikbud.go.id), and no private or unauthorized information is accessed.

I do not encourage or support the use of this tool for cybercrime, illegal activities, or privacy violations. This project is intended to be used responsibly for learning, academic exploration, and public data analysis.

## Acknowledgments

A special thank you to the developer [IlhamriSKY](https://github.com/IlhamriSKY/PDDIKTI-kemdikbud-API) for creating the `pddiktipy` project. This tool utilizes a highly optimized, lightweight, and locally integrated version of the `pddiktipy` wrapper to fetch data securely and efficiently from the official servers.

## About This Project

StudentSnipe is a terminal-based tool designed to legally search and retrieve verified student data using the PDDIKTI service. Developed entirely in Python, it offers a clean, cross-platform, and beginner-friendly interface suitable for academic workflows, data validation, and efficient access to official student information.

Whether you are a student, educator, or enthusiast, this tool can serve as a base for deeper educational software or automation ideas.

## Screenshots

### Main Menu
![Main Menu](display/main.jpg)

### Search Results
![Search Results](display/screen.jpg)

## Features

### Core Features
* Search student data by Full Name or NIM
* Displays comprehensive information:
  * Full Name
  * Student ID (NIM)
  * Program of Study
  * University
  * Enrollment Status
  * Angkatan (Year)
* Interactive and beautiful CLI interface with Rich library
* Open-source and modifiable
* Ideal for academic analysis and ethical OSINT tasks

### Advanced Features
* Multiple Search Results: View all matching students, not just the first
* Smart Caching: Faster searches with 24-hour cache
* Search History: Track your last 50 searches
* Export Data: Save results to JSON, CSV, or TXT
* Batch Processing: Search multiple students from a file
* Enhanced UI: Beautiful tables, progress bars, and interactive menus
* Performance: Optimized with caching and rate limiting

## System Workflow

The application operates using a streamlined process to ensure minimal API calls and maximum performance.

```mermaid
flowchart TD
    A[User] -->|Enters Name or NIM| B(Main Menu interface)
    B -->|Check Cache| C{Is Data Cached?}
    C -->|Yes| D[Load from Local Cache]
    C -->|No| E[Initialize API Client]
    E -->|Send Request| F[PDDIKTI API Servers]
    F -->|Return Data| E
    E -->|Parse and Format Data| G[Format Module]
    G -->|Save to Cache| H[(Local JSON Cache)]
    H --> D
    G --> D
    D -->|Render Interface| I[Terminal Display]
    I --> A
```

### Workflow Explanation
1. **User Input**: The user initiates a search query by providing a name or NIM through the interactive terminal menu.
2. **Cache Validation**: The system first checks the local storage to see if the requested data was searched recently (within 24 hours).
3. **Data Retrieval**:
   * If the data is cached, it is instantly loaded from the local files, bypassing the network request.
   * If the data is not cached, the internal API client sends a request to the PDDIKTI servers.
4. **Data Processing**: The raw data from the server is parsed, cleaned, and formatted into a standardized dictionary.
5. **Storage and Display**: The newly acquired data is saved to the local cache for future use, and the display module renders it into a beautiful, readable table in the terminal.

## Quick Start

### Requirements
* Python 3.6 or newer
* Git (optional, for cloning)
* Internet access (for dependency installation and data fetching)

### Cloning the Repository

#### Windows / Linux / macOS
```bash
git clone https://github.com/davizofficial/StudentSnipe.git
cd StudentSnipe
```

### Running the Application

It is highly recommended to run this application inside a virtual environment to prevent dependency conflicts.

#### On Windows
1. Install Python from python.org
2. Open Command Prompt or PowerShell:
```cmd
cd path\to\StudentSnipe
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

#### On Linux / macOS
```bash
cd /path/to/StudentSnipe
python3 -m venv venv
source venv/bin/activate
pip3 install -r requirements.txt
python3 main.py
```

## Developer Tips
* Prefer terminals with color support (e.g., Windows Terminal, iTerm2, or GNOME Terminal).
* Use Python 3.6+ for f-string compatibility.

## Call for Contributions

We strongly believe in the power of open-source and community collaboration! Whether you are a beginner looking for your first pull request or an experienced developer wanting to add advanced features, your contributions are highly appreciated.

**How you can contribute:**
* **Report Bugs:** Find something that is not working? Open an issue.
* **Suggest Features:** Have a brilliant idea? We would love to hear it.
* **Submit Pull Requests:** Fork the repository, create a new branch, write your code, and submit a PR.
* **Improve Documentation:** Typos and unclear instructions can always be fixed.

Please head over to our [GitHub Issues](https://github.com/davizofficial/StudentSnipe/issues) page to join the discussion. Let us build something amazing together!

## Author
Created by **[Daviz Arva]**

*This is not a scraping or illegal harvesting tool — StudentSnipe mimics a user-facing search of publicly available records.*
