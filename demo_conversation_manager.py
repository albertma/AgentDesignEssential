import json
from typing import List, Dict
from datetime import datetime



class SimpleLLM:
    """一个极简的模拟 LLM，仅根据状态和上下文生成回复。"""

    def __call__(self, state: Dict[str, object]) -> str:
        user_message = state["latest_user_message"]
        summary = state["summary"]
        history = state["history"]

        if "总结" in user_message:
            return f"当前摘要：{summary}"

        if "名字" in user_message:
            if "小明" in summary:
                return "我记得你叫小明。"
            return "我还不知道你的名字。"

        if history:
            return f"你刚刚说的是：{user_message}。当前摘要为：{summary}"
        return f"我收到你的消息：{user_message}" 


class ConversationManager:
    """更接近 LangGraph 风格的对话管理器：使用状态 + 摘要压缩。"""

    def __init__(self, llm, max_turns: int = 3):
        """创建一个对话管理

        Args:
            llm (_type_): 大模型实例
            max_turns (int, optional): Defaults to 3.
        """
        self.llm = llm
        self.max_turns = max_turns
        self.state: Dict[str, object] = {
            "summary": "还没有任何记忆。",
            "history": [],
            "latest_user_message": "",
        }

    def _summarize_history(self) -> str:
        """简单摘要：把最近几轮对话压缩成一段短文本。"""
        print("触发摘要压缩逻辑... \n")
        history = self.state["history"]
        if not history:
            return "还没有任何记忆。"

        recent_text = " \n".join([(item["content"]+"@"+str(item["timestamp"])) 
                                  for item in history[-self.max_turns:]])
        return f"最近对话摘要：{recent_text}"

    def _update_summary_if_needed(self) -> None:
        """当历史消息积累到一定程度时，更新摘要。"""
        history = self.state["history"]
        if len(history) >= self.max_turns * 2:
            self.state["summary"] = self._summarize_history()
            self.state["history"] = []

    def chat(self, user_message: str) -> str:
        # 1. 更新当前输入
        self.state["latest_user_message"] = user_message

        # 2. 把当前消息加入短期历史
        self.state["history"].append({"role": "user", "content": user_message, "timestamp": datetime.now().time()})

        # 3. 生成回复（基于当前状态）
        reply = self.llm(self.state)

        # 4. 把助手回复加入历史
        self.state["history"].append({"role": "assistant", "content": reply, "timestamp": datetime.now().time()})

        # 5. 触发摘要压缩逻辑
        self._update_summary_if_needed()

        # 6. 让摘要进入状态，下一轮继续可用
        if self.state["summary"] == "还没有任何记忆。":
            if "小明" in user_message:
                self.state["summary"] = "用户自我介绍为小明。"

        return reply


if __name__ == "__main__":
    llm = SimpleLLM()
    manager = ConversationManager(llm, max_turns=2)

    print(manager.chat("你好，我叫小明"))
    print(manager.chat("你还记得我的名字吗"))
    print(manager.chat("请总结一下我们刚才聊了什么"))
    print(manager.chat("再说一遍你刚才记住的内容"))

    print("\n当前状态：")
    print(json.dumps(manager.state, ensure_ascii=False, indent=2))
