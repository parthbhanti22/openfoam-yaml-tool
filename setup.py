from setuptools import setup, find_packages

setup(
    name="fossee_openfoam_tool",
    version="1.0.0",
    description="A Tree-based OpenFOAM YAML Configuration Tool for FOSSEE 2026",
    author="Candidate",
    packages=find_packages(),
    install_requires=[
        "ruamel.yaml",
    ],
    entry_points={
        "console_scripts": [
            "openfoam-tree=main:main",
        ],
    },
)
