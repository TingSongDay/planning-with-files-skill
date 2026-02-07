from setuptools import setup, find_packages

setup(
    name="planning-with-files-skill",
    version="1.0.0",
    packages=find_packages(),
    install_requires=["pydantic>=2.0", "pyyaml>=6.0"],
    package_data={"planning_with_files": ["*.md", "*.json", "*.yaml"]},
    description="Autonomous file-based planning skill for OpenClaw",
    license="MIT",
)
