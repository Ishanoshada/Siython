from setuptools import setup, find_packages
from pathlib import Path

this_dir = Path(__file__).parent
long_description = (this_dir / "README.md").read_text(encoding="utf-8")

setup(
    name="siython",
    version="3.0.1",
    url="https://github.com/ishanoshada/siython",
    project_urls={
        "Repository": "https://github.com/ishanoshada/siython",
        "Issues": "https://github.com/ishanoshada/siython/issues",
    },
    description=(
        "AES-256-GCM encryption for text, files, and runnable Python scripts."
    ),
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=["cryptography>=41.0.0"],
    entry_points={
        "console_scripts": [
            "siython=siython.cli:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3 :: Only",
        "Operating System :: OS Independent",
        "Topic :: Text Processing",
    ],
)
