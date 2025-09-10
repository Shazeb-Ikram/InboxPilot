from setuptools import setup, find_packages

setup(
    name="inboxpilot",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "google-api-python-client",
        "gspread",
        "gradio",
        "llama-cpp-python",
    ],
    entry_points={
        "console_scripts": [
            "inboxpilot = inboxpilot.main:main"
        ]
    },
    python_requires=">=3.10",
)
