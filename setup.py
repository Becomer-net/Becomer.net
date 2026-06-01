from setuptools import setup, find_packages

setup(
    name="becomer",
    version="0.1.2",
    description="Persistent memory API for any LLM — Python SDK + MCP server",
    long_description=(
        "BECOMER gives any LLM persistent memory. "
        "Store, recall, and forget memories via a simple API. "
        "Includes a built-in MCP server for Claude Desktop and compatible clients. "
        "See https://becomer.net for full documentation."
    ),
    long_description_content_type="text/plain",
    author="BECOMER",
    author_email="hello@becomer.net",
    url="https://becomer.net",
    project_urls={
        "Documentation": "https://becomer.net",
    },
    packages=find_packages(exclude=["__pycache__"]),
    python_requires=">=3.9",
    install_requires=[],
    entry_points={
        "console_scripts": ["becomer=becomer.__main__:main"],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    keywords=["memory", "llm", "ai", "mcp", "claude", "gpt", "persistent-memory"],
)
