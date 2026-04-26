from setuptools import setup, find_packages

setup(
    name="ml-data-preparation-system-full-package",
    version="0.2.0",
    description="One-stop ad-hoc data cleaning and ML data preparation toolkit",
    packages=find_packages(),
    install_requires=[
        "pandas",
        "numpy",
        "scipy",
        "scikit-learn",
        "matplotlib",
        "seaborn",
        "category-encoders",
        "pyyaml",
    ],
)
