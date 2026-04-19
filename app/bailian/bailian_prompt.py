from langchain_core.prompts import ChatPromptTemplate,ChatMessagePromptTemplate,FewShotPromptTemplate,PromptTemplate
from langchain_openai import ChatOpenAI
# ========== TOOls ==========
from pydantic import SecretStr

llm = ChatOpenAI(
    model="qwen3.6-plus",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=SecretStr("sk-5b1a89ba3cc249f380299a5deda7b0dd"),
    streaming=True,    
)
 
system_message_template = ChatMessagePromptTemplate.from_template(
    template="你是一位{role}专家，擅长回答{domain}领域的问题。",
    role="system",
)
 
human_message_template = ChatMessagePromptTemplate.from_template(
    template="用户问题:{question}",
    role="user",
)
# 创建提示词模板
chatPromptTemplate = ChatPromptTemplate.from_messages([
    system_message_template,
    human_message_template,   
])


# 模板 + 变量 = 提示词
prompt = chatPromptTemplate.format_messages(
    role="聊天",
    domain="简单",
    question="你好？"
)
examples_template="输入：{input}\n输出：{output}"
examples = [
    {"input":"将'Hello'翻译成中文","output":"你好"},
    {"input":"将'Goodbye'翻译成中文","output":"再见"},
    {"input":"将'pen'翻译成中文","output":"笔"},
]

few_shot_prompt_template = FewShotPromptTemplate(
    examples=examples, 
    example_prompt=PromptTemplate.from_template(examples_template),
    prefix="请将一下英文翻译成中文",
    suffix="输入:{text}\n输出:",
    input_variables=["text"]        
)

prompt = few_shot_prompt_template.format(text="Thank you")
print(prompt)

# resp = llm.stream(prompt)
chain = few_shot_prompt_template | llm

resp = chain.stream(input = {"text": "I love you"})
for chunk in resp:
    print(chunk.content,end="")
