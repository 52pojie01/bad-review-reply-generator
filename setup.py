from setuptools import setup, find_packages

setup(
    name="review-reply-generator",
    version="1.0.0",
    description="AI差评回复客服神器 - 差评智能分析与回复生成工具",
    author="52pojie01",
    packages=find_packages(),
    include_package_data=True,
    package_data={
        "review_reply": ["templates/*.json"],
    },
    install_requires=[
        "click>=8.0.0",
    ],
    entry_points={
        "console_scripts": [
            "review=review_reply.cli:cli",
        ],
    },
    python_requires=">=3.10",
)
