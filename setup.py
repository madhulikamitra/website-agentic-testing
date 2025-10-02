# setup.py
from setuptools import setup, find_packages

setup(
    name="website-testing-agent",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "playwright>=1.40.0",
        "python-dotenv>=1.0.0"
    ],
)