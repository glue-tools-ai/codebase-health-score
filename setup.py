from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="codebase-health-score",
    version="1.0.0",
    author="Glue",
    author_email="hello@glue.tools",
    description="Calculate a health score for any Git repository",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/glue-ai/codebase-health-score",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Version Control :: Git",
    ],
    python_requires=">=3.8",
    install_requires=[
        "GitPython>=3.1.0",
        "click>=8.0.0",
        "rich>=10.0.0",
    ],
    entry_points={
        "console_scripts": [
            "codebase-health=codebase_health.cli:main",
        ],
    },
    include_package_data=True,
)
