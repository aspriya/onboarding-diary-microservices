from setuptools import setup, find_packages

setup(
    name="shared",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.110.0",
        "pydantic>=2.0.0",
        "python-jose[cryptography]>=3.3.0",
    ],
)
