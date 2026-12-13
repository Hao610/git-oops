try:
    from setuptools import setup, find_packages
except ImportError:
    from distutils.core import setup
    find_packages = lambda: ["git_oops", "src"]

setup(
    name="git-oops",
    version="1.3.1",
    description="The Dual-Mode Terminal Crash Fixer & Autonomous AI Agent Safety Harness (Final Edition).",
    author="Hao610",
    packages=find_packages(),
    entry_points={
        "console_scripts": [
            "git-oops = git_oops.cli:main",
        ],
    },
    python_requires=">=3.9",
)
