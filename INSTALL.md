# Installation Guide for GChat

This guide will walk you through the steps to set up and install GChat on your local machine.

## Prerequisites

*   **Python 3.7+:** GChat requires Python 3.7 or newer. You can download it from [python.org](https://www.python.org/downloads/).

## Steps

1.  **Clone the Repository (if applicable):**

    If you received GChat as a repository, clone it using Git:

    ```bash
    git clone https://github.com/your-repo/gchat.git # Replace with actual repository URL
    cd gchat
    ```

    If you received just the `gchat.py` file, navigate to the directory where you saved it.

2.  **Install Dependencies:**

    GChat relies on `aiortc` and `paho-mqtt` libraries. You can install them using pip:

    ```bash
    pip install aiortc paho-mqtt
    ```

    It's recommended to use a virtual environment to manage dependencies.

    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    pip install aiortc paho-mqtt
    ```

3.  **Verify Installation:**

    You can try running the script to see if it starts without errors:

    ```bash
    python gchat.py
    ```

    You should see an output similar to:
    `[*] GChat [your_id] active. Room: gchat_secure_room_77`

    Press `Ctrl+C` to exit the program.

Now that GChat is installed, proceed to `MANUAL.md` for instructions on how to use it.
