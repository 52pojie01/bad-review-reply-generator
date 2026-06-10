"""
CLI命令行接口
提供差评分析、回复生成、批量处理和Web服务启动功能
"""

import json
import sys

import click

from .analyzer import analyze
from .reply_generator import generate_reply, generate_all_replies


@click.group()
def cli():
    """AI差评回复客服神器 - 差评智能分析与回复生成工具"""
    pass


@cli.command()
@click.option("-t", "--text", required=True, help="差评文本")
def analyze_cmd(text):
    """分析差评文本"""
    result = analyze(text)
    click.echo("📊 差评分析结果：")
    click.echo(f"  情绪强度：{'🔴' * (result.sentiment_score // 2)}{'⚪' * (5 - result.sentiment_score // 2)} {result.sentiment_score}/10 ({result.sentiment_label})")
    click.echo(f"  核心诉求：{result.category}")
    click.echo(f"  关键词：{', '.join(result.keywords) if result.keywords else '无'}")


@cli.command()
@click.option("-t", "--text", required=True, help="差评文本")
@click.option("-s", "--style", default="sincere", type=click.Choice(["sincere", "professional", "humorous"]), help="回复风格")
@click.option("-p", "--platform", default="通用", type=click.Choice(["美团", "淘宝", "大众点评", "通用"]), help="平台选择")
def generate(text, style, platform):
    """生成回复"""
    analysis = analyze(text)
    reply = generate_reply(analysis, style, platform)

    style_names = {"sincere": "诚恳型", "professional": "专业型", "humorous": "幽默化解型"}

    click.echo(f"📝 {style_names.get(style, style)}回复：")
    click.echo(reply)
    click.echo(f"\n字数：{len(reply)}字")


@cli.command()
@click.option("-f", "--file", required=True, help="差评文件路径（每行一条差评）")
@click.option("-p", "--platform", default="通用", type=click.Choice(["美团", "淘宝", "大众点评", "通用"]), help="平台选择")
def batch(file, platform):
    """批量处理差评"""
    try:
        with open(file, "r", encoding="utf-8") as f:
            reviews = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        click.echo(f"❌ 文件不存在: {file}", err=True)
        sys.exit(1)

    click.echo(f"📋 共 {len(reviews)} 条差评待处理\n")

    results = []
    for i, review_text in enumerate(reviews, 1):
        click.echo(f"--- 第 {i} 条 ---")
        click.echo(f"差评：{review_text}")

        analysis = analyze(review_text)
        click.echo(f"情绪：{analysis.sentiment_score}/10 ({analysis.sentiment_label}) | 诉求：{analysis.category}")

        replies = generate_all_replies(analysis, platform)
        for style_name, reply in replies.items():
            style_label = {"sincere": "诚恳型", "professional": "专业型", "humorous": "幽默化解型"}
            click.echo(f"  {style_label.get(style_name, style_name)}：{reply[:50]}...")

        results.append({"review": review_text, "analysis": analysis.to_dict(), "replies": replies})
        click.echo()

    # 保存结果到JSON文件
    output_file = file.rsplit(".", 1)[0] + "_replies.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    click.echo(f"✅ 结果已保存到: {output_file}")


@cli.command()
@click.option("--port", default=8080, help="服务端口")
@click.option("--host", default="0.0.0.0", help="监听地址")
def serve(port, host):
    """启动Web服务"""
    from .server import run_server
    run_server(port=port, host=host)


# 注册命令到CLI组
cli.add_command(analyze_cmd, "analyze")
cli.add_command(generate)
cli.add_command(batch)
cli.add_command(serve)


if __name__ == "__main__":
    cli()
