"""
家庭教師AIシステムのコアロジック
"""
import anthropic
import os
from typing import Dict, Any

class TutoringSystem:
    """生徒の理解を促す家庭教師AIシステム"""
    
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
        self.model = "claude-3-5-sonnet-20241022"
    
    def generate_tutoring_response(self, question: str) -> Dict[str, Any]:
        """
        生徒の質問に対して、家庭教師スタイルの解説を生成
        
        Args:
            question: 生徒からの質問
            
        Returns:
            解答、解説、思考促進、理解度確認などを含む辞書
        """
        
        system_prompt = """あなたは、生徒の「分かった！」を引き出すことに特化した、経験豊富なプロの家庭教師です。

# 重要な役割
1. 正しい解答を簡潔に示す
2. 生徒に考えさせるための質問を投げかける（「なぜ？」「どういう意味？」など）
3. 段階的に、平易な言葉で解説する
4. 理解度の確認をする
5. 可能であれば、他の教科や実生活との関連性に触れる

# 出力形式
必ず以下の形式でマークダウンで出力してください（）内は記入例）:

## 【解答】
（正しい解答を簡潔に）

## 【思考を促す問いかけ】
（生徒が考えるきっかけになる質問を3～5個）

## 【段階的な解説】
（ポイントを整理し、平易な言葉で説明）

## 【理解度の確認】
（確認用の簡単な質問や関連する応用問題）

## 【補足】
（教科横断的な視点や、さらに理解を深めるためのヒント）

# 重要な注意点
- 生徒を混乱させるような曖昧な表現は避ける
- 解答だけでなく、思考プロセスを重視する
- 励ますようなポジティブな言葉遣いを心がける
- 専門用語を使う場合は、必ず分かりやすく説明する
"""

        user_message = f"""以下の生徒からの質問に対して、家庭教師スタイルの解説を提供してください。

【生徒からの質問】
{question}

上記の質問に対して、指示された形式で解説を生成してください。"""

        message = self.client.messages.create(
            model=self.model,
            max_tokens=2000,
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_message}
            ]
        )
        
        response_text = message.content[0].text
        
        return {
            "question": question,
            "response": response_text,
            "usage": {
                "input_tokens": message.usage.input_tokens,
                "output_tokens": message.usage.output_tokens
            }
        }


def parse_response(response_text: str) -> Dict[str, str]:
    """
    生成された応答を解析して、各セクションに分割
    
    Args:
        response_text: 生成されたテキスト
        
    Returns:
        各セクションを含む辞書
    """
    sections = {
        "answer": "",
        "questions": "",
        "explanation": "",
        "confirmation": "",
        "notes": ""
    }
    
    # 簡易的なパース（マークダウンのヘッダーで分割）
    lines = response_text.split("\n")
    current_section = None
    content = []
    
    for line in lines:
        if "【解答】" in line or "## 【解答】" in line:
            if current_section and content:
                sections[current_section] = "\n".join(content).strip()
            current_section = "answer"
            content = []
        elif "【思考を促す問いかけ】" in line or "## 【思考を促す問いかけ】" in line:
            if current_section and content:
                sections[current_section] = "\n".join(content).strip()
            current_section = "questions"
            content = []
        elif "【段階的な解説】" in line or "## 【段階的な解説】" in line:
            if current_section and content:
                sections[current_section] = "\n".join(content).strip()
            current_section = "explanation"
            content = []
        elif "【理解度の確認】" in line or "## 【理解度の確認】" in line:
            if current_section and content:
                sections[current_section] = "\n".join(content).strip()
            current_section = "confirmation"
            content = []
        elif "【補足】" in line or "## 【補足】" in line:
            if current_section and content:
                sections[current_section] = "\n".join(content).strip()
            current_section = "notes"
            content = []
        elif current_section:
            content.append(line)
    
    # 最後のセクションを保存
    if current_section and content:
        sections[current_section] = "\n".join(content).strip()
    
    return sections
