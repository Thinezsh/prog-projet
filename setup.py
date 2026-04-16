from setuptools import setup, find_packages

setup(
    name="slideswipe",
    version="0.1.0",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "pygame>=2.0",
        "numpy>=2.4.3"
    ],
    entry_points={
        "console_scripts": [
            "slideswipe = game.main:start",
        ],
    },
)
