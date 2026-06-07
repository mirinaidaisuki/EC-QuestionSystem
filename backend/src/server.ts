import express, { Express, Request, Response } from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import axios from 'axios';

dotenv.config();

const app: Express = express();
const port = process.env.PORT || 5000;
const ollamaUrl = process.env.OLLAMA_URL || 'http://localhost:11434';
const ollamaModel = process.env.OLLAMA_MODEL || 'mistral';

// Middleware
app.use(cors({
  origin: process.env.FRONTEND_URL || 'http://localhost:3000',
  credentials: true
}));
app.use(express.json());

// ヘルスチェック
app.get('/health', (req: Request, res: Response) => {
  res.json({ status: 'OK', ollama: ollamaUrl, model: ollamaModel });
});

// Ollama 接続確認
app.get('/api/check-ollama', async (req: Request, res: Response) => {
  try {
    const response = await axios.get(`${ollamaUrl}/api/tags`);
    res.json({ 
      connected: true, 
      models: response.data.models || [],
      currentModel: ollamaModel 
    });
  } catch (error: any) {
    res.status(500).json({ 
      connected: false, 
      error: 'Ollama に接続できません。Ollama が起動しているか確認してください。',
      details: error.message 
    });
  }
});

// 質問処理エンドポイント
app.post('/api/ask', async (req: Request, res: Response) => {
  try {
    const { question, subject } = req.body;

    if (!question) {
      res.status(400).json({ error: '質問を入力してください' });
      return;
    }

    if (!subject) {
      res.status(400).json({ error: '教科を選択してください' });
      return;
    }

    // プロンプト生成
    const systemPrompt = `あなたは、生徒の「分かった！」を引き出すことに特化した、経験豊富なプロの家庭教師です。

以下のルールに従って、生徒の質問に対応してください：

1. まず、質問された問題の正しい解答を簡潔に示す
2. その後、生徒が自分で考えられるような質問を投げかける（なぜそうなると思う？など）
3. 段階的に、分かりやすく解説する（専門用語は避け、平易な言葉で）
4. 理解度を確認するための簡単な質問を提示する
5. 可能であれば、他の教科や実生活との関連性にも触れる

以下のフォーマットで出力してください：

【解答】
（解答を簡潔に）

【解説】
（思考を促す問いかけ）

（段階的な解説）

（理解度の確認）

【補足】
（教科横断的な視点や、さらに理解を深めるためのヒント）`;

    const userMessage = `【教科】${subject}\n\n【質問】${question}`;

    // Ollama API 呼び出し
    try {
      const response = await axios.post(
        `${ollamaUrl}/api/generate`,
        {
          model: ollamaModel,
          prompt: `${systemPrompt}\n\n${userMessage}`,
          stream: false,
          temperature: 0.7,
        },
        { timeout: 60000 }
      );

      const explanation = response.data.response || '';

      res.json({
        success: true,
        question,
        subject,
        explanation,
        timestamp: new Date().toISOString(),
        model: ollamaModel,
      });
    } catch (ollamaError: any) {
      console.error('Ollama Error:', ollamaError.message);
      
      if (ollamaError.code === 'ECONNREFUSED') {
        res.status(503).json({
          success: false,
          error: 'Ollama に接続できません。Ollama が起動しているか確認してください。',
          details: 'ollama serve コマンドでOllamaを起動してください。'
        });
      } else {
        res.status(500).json({
          success: false,
          error: 'AI処理中にエラーが発生しました',
          details: ollamaError.message
        });
      }
    }
  } catch (error: any) {
    console.error('Error:', error);
    res.status(500).json({
      success: false,
      error: error.message || 'エラーが発生しました',
    });
  }
});

app.listen(port, () => {
  console.log(`🚀 Server is running at http://localhost:${port}`);
  console.log(`📚 EC疑問解消システム - バックエンド起動完了`);
  console.log(`🤖 Ollama: ${ollamaUrl}`);
  console.log(`📦 Model: ${ollamaModel}`);
});
