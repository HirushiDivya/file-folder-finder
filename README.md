# Universal File & Folder Finder

A Python desktop GUI utility built with **Tkinter** and **`ttk`** that scans available system drives in the background and lets you search for files, folders, photos, songs, PDFs, and Word documents by name while displaying their full file paths.

## Features

* **Multi-Drive Background Indexing:** Automatically scans available drives (`C:\`, `D:\`, etc.) in a background thread so the UI stays responsive, with a **Re-Index Drives** button to refresh results.
* **Smart Word-Match Ranking:** Prioritizes exact matches first, followed by prefix matches, word/token matches, and partial substring matches so relevant items appear at the top.
* **File & Folder Type Filters:** Filter results by **All**, **Files**, **Folders**, **Photos**, **Songs**, **PDF**, and **Words**.
* **Name Sorting:** Toggle between relevance order, ascending (`A → Z`), and descending (`Z → A`) name sorting from the toolbar or the **Name** table column header.
* **Quick Open Actions:** Double-click any result or use **Open Item** to launch the file/folder, or click **Open Folder Location** to open its parent directory.
* **Noise Filtering:** Skips common system, hidden/cache, and dependency directories (such as `Windows`, `Program Files`, `AppData`, `node_modules`, `.git`, `venv`, and `site-packages`) during indexing.

## Tech Stack

* **Language:** Python 3.x
* **GUI & Standard Modules:** `tkinter`, `ttk`, `os`, `string`, `threading`

## Project Structure

```text
universal-file-folder-finder/
├── file_finder.py   # Main application script (GUI, indexing, filtering, sorting & open actions)
└── README.md        # Project documentation
```

## Getting Started

### Prerequisites

* **Python 3.x** installed on Windows (Tkinter is included with standard Windows Python installations).

### Run the Application

1. Clone or download this repository:
   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/universal-file-folder-finder.git
   cd universal-file-folder-finder
   ```
2. Run the script:
   ```bash
   python file_finder.py
   ```

## Usage

1. Wait for the initial drive scan to finish (shown in the bottom status bar) or click **Re-Index Drives** anytime to update the index.
2. Enter a file or folder name in the search bar and press **Enter** or click **Search**.
3. Select a category filter (**All**, **Files**, **Folders**, **Photos**, **Songs**, **PDF**, **Words**) if you want to narrow down results.
4. Click **Name** (or the sort button) to switch between relevance order and `A → Z` / `Z → A` sorting.
5. Select a row and click **Open Item** (or double-click) to open it, or click **Open Folder Location** to open the containing folder.

## Notes

* `os.startfile()` is used to open files and folders, which is specific to **Windows**.
* Very large drives may take a little time during initial indexing; clicking **Re-Index Drives** refreshes the in-memory index with newly created or moved files.
