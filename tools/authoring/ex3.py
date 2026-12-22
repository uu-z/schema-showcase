from dsl import *
Q = lambda q, o, a, e: step("小测", "检查一下", "选出正确的说法。", tag="小测", visual=quiz(q, o, a, e))
QE = lambda q, o, a, e: step("Quiz", "Check yourself", "Pick the correct statement.", tag="QUIZ", visual=quiz(q, o, a, e))
# ---------- Reading financial statements (large tables, row highlights) ----------
IS = [["营业收入", "1,000", "860"], ["营业成本", "−600", "−530"], ["毛利", "400", "330"], ["销售费用", "−90", "−80"], ["管理费用", "−70", "−65"], ["研发费用", "−90", "−70"], ["营业利润", "150", "115"], ["利息费用", "−10", "−12"], ["利润总额", "140", "103"], ["所得税", "−35", "−26"], ["净利润", "105", "77"]]
def ist(hl): return table(["项目（万元）", "本年", "上年"], IS, caption="利润表", highlight=hl, total=[2, 6, 10])
BS = [["货币资金", "100", "短期借款", "100"], ["应收账款", "200", "应付账款", "200"], ["存货", "150", "长期借款", "200"], ["流动资产合计", "450", "负债合计", "500"], ["固定资产", "750", "所有者权益", "700"], ["资产总计", "1,200", "负债和权益总计", "1,200"]]
def bst(hl): return table(["资产", "金额", "负债与权益", "金额"], BS, caption="资产负债表（年末，万元）", highlight=hl, total=[3, 5])
emit({"id": "reading-financials", "title": "如何读财报", "lang": "zh", "icon": "📑", "accent": "blue", "category": ["经济与金融", "会计"],
      "description": "拿一份演示公司的利润表和资产负债表，一行一行读，再算出五个最常用的比率。"},
 [module("read", "逐行读表", [
  lesson("income", "读利润表", "从上往下读：收入、毛利、营业利润、净利润。", minutes=6, level="入门", steps=[
    step("先看收入", "第一行：收入和它的增长", "收入从 860 增长到 1,000，增长 16.3%。读任何一行都要和上年比，单看一个数没有意义。", tag="收入", teaches="每个数字都要和上年比", visual=ist([0])),
    step("毛利", "毛利：卖东西本身赚不赚钱", "毛利 = 收入 − 营业成本 = 400。毛利率 40%，上年 38.4%。毛利率上升，说明产品涨价了或成本降了。", tag="毛利", teaches="毛利率看产品本身的盈利能力", visual=ist([1, 2])),
    step("三项费用", "费用：钱花在了哪", "销售、管理、研发三项费用合计 250，占收入 25%。研发费用从 70 增加到 90，增速高于收入，说明公司在加大投入。", tag="费用", visual=ist([3, 4, 5])),
    step("营业利润", "营业利润：主业赚了多少", "毛利扣掉三项费用得到营业利润 150，营业利润率 15%。这是衡量主营业务的核心数字，不受借款多少和税率影响。", tag="利润", teaches="营业利润反映主业盈利", visual=ist([6])),
    step("净利润", "净利润：最后属于股东的", "再扣利息和所得税，净利润 105，净利率 10.5%，比上年的 77 增长 36.4%。利润增速高于收入增速，是毛利率上升的结果。", tag="利润", visual=ist([7, 9, 10])),
    step("三个率", "三个利润率放在一起", "同一张表，三个层次。", tag="小结", teaches="毛利率、营业利润率、净利率逐层递减",
         visual=bars([("毛利率", 40, "40.0%"), ("营业利润率", 15, "15.0%"), ("净利率", 10.5, "10.5%", "ok")], unit="%")),
    Q("收入 1,000、营业成本 600。毛利率是？", ["60%", "40%", "15%", "10.5%"], 1, "毛利 = 1,000 − 600 = 400；毛利率 = 400 ÷ 1,000 = 40%。"),
  ]),
  lesson("balance", "读资产负债表与比率", "有什么、欠什么，以及五个常用比率。", minutes=7, level="入门", steps=[
    step("左右", "左边是资产，右边是来源", "资产总计 1,200，等于负债 500 加所有者权益 700。先确认这条等式，再往下读。", tag="结构", teaches="资产 = 负债 + 所有者权益", visual=bst([5])),
    step("负债率", "资产负债率：多少是借来的", "负债 500 ÷ 资产 1,200 = 41.7%。比率越高，财务杠杆越大。不同行业差别很大，要和同行比。", tag="比率", teaches="资产负债率 = 负债 ÷ 资产",
         visual=formula("资产负债率 = 负债合计 / 资产总计", example="500 / 1,200", result="= 41.7%")),
    step("流动比率", "流动比率：短期还不还得起", "流动资产 450 ÷ 流动负债（短期借款 100 + 应付账款 200）300 = 1.5。大于 1 表示一年内能变现的资产多于一年内要还的债。", tag="比率", teaches="流动比率 = 流动资产 ÷ 流动负债", visual=bst([0, 1, 2, 3])),
    step("ROE", "净资产收益率：股东的钱赚了多少", "净利润 105 ÷ 所有者权益 700 = 15%。这是衡量股东回报最常用的指标。（简化起见用年末权益。）", tag="比率", teaches="ROE = 净利润 ÷ 所有者权益",
         visual=formula("ROE = 净利润 / 所有者权益", example="105 / 700", result="= 15%")),
    step("杜邦", "杜邦分解：ROE 从哪来", "把 ROE 拆成三个因子：赚钱能力、周转速度、杠杆。同样 15% 的 ROE，靠高利润率和靠高杠杆是完全不同的公司。", tag="分解", teaches="ROE = 净利率 × 周转率 × 权益乘数",
         visual=formula("ROE = 净利率 × 资产周转率 × 权益乘数", [("净利率", "净利润 ÷ 收入 = 10.5%"), ("资产周转率", "收入 ÷ 资产 = 0.83"), ("权益乘数", "资产 ÷ 权益 = 1.71")], "10.5% × 0.83 × 1.71", "≈ 15%")),
    step("动手试", "三个因子怎样影响 ROE", "拖动三个因子。把权益乘数拉高，ROE 上升，但那是靠多借钱换来的。", tag="互动",
         visual=calc([inp("m", "净利率", 1, 30, 10.5, 0.5, "%"), inp("t", "资产周转率", 0.2, 3, 0.83, 0.01, "次"), inp("k", "权益乘数", 1, 10, 1.71, 0.01, "倍")], [out("ROE", "m*t*k", "%", 1, tone="ok"), out("对应资产负债率", "(1-1/k)*100", "%", 1, tone="warn")], ("k", "m*t*k", "ROE %"))),
    Q("两家公司 ROE 都是 20%。甲靠高净利率，乙靠高权益乘数。哪家的财务风险更高？", ["甲", "乙", "一样", "无法判断"], 1, "权益乘数高意味着负债多，经营恶化时更容易陷入偿债困难。"),
  ]),
 ])])
# ---------- Transformer (English, paper, diagram + formula) ----------
S = [{"id": "paper", "title": "Vaswani et al., Attention Is All You Need (2017)", "url": "https://arxiv.org/abs/1706.03762"}]
C = ["paper"]
BL = [("in", "Input embedding"), ("pos", "+ Positional encoding"), ("att", "Multi-head attention"), ("n1", "Add & Norm"), ("ff", "Feed-forward network"), ("n2", "Add & Norm"), ("out", "Output to next layer")]
BK = [("in", "pos"), ("pos", "att"), ("att", "n1"), ("pos", "n1", "residual"), ("n1", "ff"), ("ff", "n2"), ("n1", "n2", "residual"), ("n2", "out")]
emit({"id": "transformer", "title": "How a Transformer works", "lang": "en", "icon": "🤖", "accent": "purple", "category": ["计算机", "人工智能"],
      "description": "The encoder layer and scaled dot-product attention from the 2017 paper, one piece at a time."},
 [module("attention", "Attention", [
  lesson("encoder-layer", "One encoder layer", "Two sub-layers, each wrapped in a residual connection and layer normalisation.", minutes=6, level="Intermediate", steps=[
    step("Idea", "No recurrence, only attention", "Earlier sequence models read tokens one after another. The Transformer drops recurrence: every token looks at every other token directly, so the whole sequence is processed in parallel.", tag="IDEA", cite=C, teaches="Attention replaces recurrence",
         visual=cards(("🔁", "Recurrent model", "token by token; hard to parallelise", "warn"), ("🕸️", "Transformer", "all tokens attend to all tokens at once", "ok"))),
    step("Position", "Order is added back as a signal", "Without recurrence the model cannot tell word order. A **positional encoding** is added to each token embedding so position becomes part of the input.", tag="INPUT", cite=C, teaches="Positional encodings supply word order",
         visual=flow(BL, BK, active=["in", "pos"])),
    step("Attention", "Sub-layer 1: self-attention", "Each token builds a new representation as a weighted mix of all tokens in the sequence. The weights are computed from the tokens themselves.", tag="LAYER", cite=C,
         visual=flow(BL, BK, active=["pos", "att", "n1"])),
    step("Feed-fwd", "Sub-layer 2: feed-forward network", "A small two-layer network is applied to each position separately and identically. Around both sub-layers the input is added back (a residual connection) and normalised.", tag="LAYER", cite=C, teaches="Each sub-layer has a residual and a norm",
         visual=flow(BL, BK, active=["n1", "ff", "n2", "out"])),
    step("Sizes", "The base model in numbers", "The paper stacks six identical layers in the encoder and six in the decoder.", tag="NUMBERS", cite=C,
         visual=table(["Hyperparameter", "Symbol", "Base model"], [["Layers per stack", "N", "6"], ["Model dimension", "d_model", "512"], ["Feed-forward dimension", "d_ff", "2048"], ["Attention heads", "h", "8"], ["Dimension per head", "d_k = d_v", "64"]])),
    QE("Why does the Transformer need positional encodings?", ["To speed up training", "Because attention alone has no notion of token order", "To reduce memory", "To replace the feed-forward network"], 1, "Self-attention treats its input as a set; order must be injected explicitly."),
  ]),
  lesson("scaled-dot", "Scaled dot-product attention", "Queries, keys and values, and one line of algebra.", minutes=6, level="Intermediate", steps=[
    step("Q K V", "Queries, keys and values", "Each token is projected into three vectors. A **query** asks what it is looking for, a **key** says what it offers, a **value** is what gets passed on.", tag="PARTS", cite=C, teaches="Attention matches queries against keys",
         visual=cards(("❓", "Query", "what this token is looking for"), ("🏷️", "Key", "what each token offers"), ("📦", "Value", "the content that is mixed"))),
    step("Formula", "The attention formula", "Dot products of queries and keys give scores. Softmax turns scores into weights that sum to one. The output is the weighted sum of values.", tag="MATH", cite=C, teaches="Attention = softmax(QKᵀ/√d_k)V",
         visual=formula("Attention(Q,K,V) = softmax(QK^T / √d_k) V", [("Q, K, V", "query, key and value matrices"), ("d_k", "dimension of the keys"), ("softmax", "turns scores into weights summing to 1")])),
    step("Scaling", "Why divide by √d_k", "For large d_k the dot products grow large and push softmax into regions with extremely small gradients. Dividing by √d_k counteracts this.", tag="MATH", cite=C, teaches="Scaling keeps softmax gradients usable",
         visual=formula("score = q · k / √d_k", example="d_k = 64", result="divide by 8")),
    step("Heads", "Multi-head: several attentions in parallel", "Instead of one attention over 512 dimensions, the model runs h smaller ones in parallel and concatenates the results. Each head can attend to a different kind of relation.", tag="HEADS", cite=C, teaches="d_k = d_model / h",
         visual=calc([inp("d", "d_model", 64, 1024, 512, 64), inp("h", "heads h", 1, 16, 8, 1)], [out("d_k per head", "d/h", None, 0, tone="ok"), out("scale factor √d_k", "sqrt(d/h)", None, 2)], ("h", "d/h", "d_k"))),
    step("Weights", "What the weights look like", "Illustrative weights (not from the paper) for the token “it” in “The animal didn't cross the street because it was tired”. A trained head can put most weight on the word the pronoun refers to.", tag="EXAMPLE",
         visual=bars([("animal", 0.62, "0.62", "ok"), ("street", 0.14, "0.14"), ("tired", 0.11, "0.11"), ("The", 0.05, "0.05"), ("other tokens", 0.08, "0.08")])),
    QE("In the base model, d_model = 512 and h = 8. What is d_k?", ["8", "64", "512", "2048"], 1, "d_k = d_model / h = 512 / 8 = 64."),
  ]),
 ])], sources=S)
# ---------- Coffee machine manual (troubleshooting branches) ----------
S = [{"id": "manual", "title": "BrewOne 咖啡机用户手册（演示文档）"}]
C = ["manual"]
TN = [("start", "机器不出咖啡"), ("power", "电源灯亮吗？", "warn"), ("plug", "检查插头和开关", "ok"), ("water", "缺水灯亮吗？", "warn"), ("fill", "加水至 MAX 线", "ok"), ("clog", "出水很慢或滴漏？", "warn"), ("descale", "执行除垢程序", "ok"), ("svc", "联系售后", "bad")]
TL = [("start", "power"), ("power", "plug", "否"), ("power", "water", "是"), ("water", "fill", "是"), ("water", "clog", "否"), ("clog", "descale", "是"), ("clog", "svc", "否")]
emit({"id": "coffee-machine", "title": "咖啡机使用与排障", "lang": "zh", "icon": "☕", "accent": "orange", "category": ["企业知识", "产品手册"],
      "description": "把一份产品说明书编译成指示灯对照表、保养日程和可以一步步走的排障流程。演示用的虚构手册。"},
 [module("manual", "使用与排障", [
  lesson("daily", "日常使用与保养", "三个指示灯和一张保养表。", minutes=4, level="用户", steps=[
    step("指示灯", "三个指示灯的含义", "机器正面有三个指示灯。先认灯，再操作。", tag="认识", cite=C, teaches="先看灯，再判断问题",
         visual=table(["指示灯", "状态", "含义", "处理"], [["电源", "常亮", "待机，可以使用", "无需处理"], ["电源", "闪烁", "正在加热", "等待约 40 秒"], ["缺水", "常亮", "水箱水位过低", "加水至 MAX 线"], ["除垢", "常亮", "已制作约 200 杯", "执行除垢程序"]])),
    step("第一次", "第一次使用前", "手册要求首次使用前空冲两次，冲掉管路里的残留。", tag="首次", cite=C,
         visual=timeline([("第 1 步", "水箱加满清水"), ("第 2 步", "不放咖啡粉，按下出水键", "接满一杯后倒掉"), ("第 3 步", "再重复一次"), ("第 4 步", "可以正常使用", None, "ok")], 0)),
    step("保养", "保养日程", "多数故障来自水垢和咖啡渣。按日程保养可以避免。", tag="保养", cite=C, teaches="每天清渣，每周清洗，约 200 杯除垢",
         visual=table(["频率", "项目"], [["每天", "倒掉滴水盘和咖啡渣盒"], ["每周", "拆下冲煮头用清水冲洗"], ["约 200 杯 / 除垢灯亮", "执行除垢程序"], ["每 6 个月", "更换水箱滤芯"]])),
    Q("除垢灯常亮表示什么？", ["水箱没水", "已制作约 200 杯，需要除垢", "正在加热", "机器损坏"], 1, "手册规定约 200 杯后除垢灯亮起，应执行除垢程序。"),
  ]),
  lesson("troubleshoot", "不出咖啡怎么办", "按顺序排查：电源、水、水垢。", minutes=4, level="用户", steps=[
    step("总图", "排障流程", "手册的排障章节是一棵判断树。从上往下，每次只回答一个问题。", tag="总览", cite=C, teaches="按电源、水、水垢的顺序排查", visual=flow(TN, TL)),
    step("电源", "第一问：电源灯亮吗", "不亮，先检查插头是否插紧、机身背后的开关是否打开。大部分“坏了”其实是没通电。", tag="第 1 步", cite=C, visual=flow(TN, TL, active=["start", "power", "plug"])),
    step("缺水", "第二问：缺水灯亮吗", "电源正常，再看缺水灯。亮了就加水到 MAX 线，水箱要推到底卡紧。", tag="第 2 步", cite=C, visual=flow(TN, TL, active=["power", "water", "fill"])),
    step("水垢", "第三问：出水很慢吗", "有电有水但出水很慢或只滴几滴，通常是管路结垢。执行除垢程序，耗时约 20 分钟。", tag="第 3 步", cite=C, teaches="出水慢多半是水垢", visual=flow(TN, TL, active=["water", "clog", "descale"])),
    step("售后", "都不是：联系售后", "三项都排除后仍不出咖啡，不要自行拆机，联系售后并提供机身底部的序列号。", tag="第 4 步", cite=C, visual=flow(TN, TL, active=["clog", "svc"])),
    Q("电源灯常亮、缺水灯不亮，但出水只有几滴。按手册下一步应该？", ["联系售后", "执行除垢程序", "重新插拔电源", "加水"], 1, "有电有水而出水很慢，手册指向管路结垢，应先除垢。"),
  ]),
 ])], sources=S)
