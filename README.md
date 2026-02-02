# OpenFOAM YAML Configurator (FOSSEE 2026)

A robust, containerized Python tool designed to read, modify, and manage OpenFOAM YAML configuration files. Built for modern DevOps workflows, it supports both a headless CLI for CI/CD pipelines and a graphical user interface (GUI) for local development.

![GUI Screenshot](screenshot.PNG)

## Description

This tool streamlines the management of OpenFOAM simulation parameters. By leveraging `ruamel.yaml`, it ensures that all comments and structural integrity of the original configuration files are preserved during edits—a critical requirement for scientific computing workflows. The application is Dockerized, ensuring a consistent environment across Windows (WSL2), Linux, and macOS.

## Features

-   **Type Inference**: Automatically detects and converts values to `bool`, `int`, or `float`, eliminating manual type casting.
-   **Comment Preservation**: Uses `ruamel.yaml` to ensure no comments are lost or reordered when modifying files.
-   **Dockerized / Cloud-Native**: Runs entirely within a Docker container, keeping your host system clean.
-   **Cross-Platform**: Supports GUI execution via X11 forwarding, working seamlessly on Debian, Ubuntu, and Windows (via WSL2).
-   **Dual Modes**:
    -   **CLI**: For automated scripts and pipelines.
    -   **GUI**: For interactive parameter tuning.

## Installation

### Local Installation
If you prefer running without Docker (requires Python 3.11+ and Tkinter):

```bash
pip install -r requirements.txt
python main.py --help
```

### Docker Installation
The recommended way to run the tool is via Docker. Ensure you have Docker and the Docker Compose plugin installed.

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/your-repo/fossee-openfoam-tool.git
    cd fossee-openfoam-tool
    ```

2.  **Build the container**:
    ```bash
    docker compose build
    ```

## Usage

### CLI Commands
Run the tool in headless mode to inspect or modify configurations.

**Get a value**:
```bash
docker compose run --rm app python main.py config.yaml --get simulation.endTime
```

**Set a value**:
```bash
docker compose run --rm app python main.py config.yaml --set simulation.endTime=10.0
```
*Note: The tool will auto-detect that `10.0` is a float.*

### Running the GUI
To launch the graphical interface, you need an X Server running on your host machine.

**On Windows (WSL2):**
1.  Install [VcXsrv](https://sourceforge.net/projects/vcxsrv/).
2.  Launch VcXsrv with **"Disable access control"** checked.
3.  Run the GUI:
    ```bash
    docker compose run --rm app python gui.py
    ```

**On Linux:**
```bash
docker compose run --rm -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix app python gui.py
```

## License
This project is licensed under the [MIT License](LICENSE).
