from dsl import *
Q = lambda q, o, a, e: step("小测", "检查一下", "选出正确的说法。", tag="小测", visual=quiz(q, o, a, e))
QE = lambda q, o, a, e: step("Quiz", "Check yourself", "Pick the correct statement.", tag="QUIZ", visual=quiz(q, o, a, e))
# ---------- Git internals (English, code + scene) ----------
emit({"id": "git-internals", "title": "Git internals", "lang": "en", "icon": "🌿", "accent": "orange", "category": ["计算机", "软件工程"],
      "description": "What actually happens inside .git when you add, commit and branch: three object types and a handful of pointers."},
 [module("objects", "Objects", [
  lesson("three-objects", "Three kinds of object", "Everything Git stores is a blob, a tree or a commit, named by the hash of its content.", minutes=6, level="Intermediate",
   scene=scene([("work", "doc", "Working tree", 0, 0, "gray"), ("index", "box", "Index", 3, 0, "yellow", "📋"), ("store", "database", "Object store", 6, 0, "orange"), ("ref", "tile", "Branch ref", 9, 0, "green", "🔖")],
               [("work", "index", "git add"), ("index", "store", "git commit"), ("store", "ref", "points to")], [("doc", "file content", "blue"), ("key", "hash", "orange")]),
   steps=[
    step("Hash", "Content is stored under its hash", "Git is a content-addressed store. It hashes each piece of content and saves it in `.git/objects` under that hash. The same content always gets the same name, so it is stored once.", tag="IDEA", teaches="Objects are named by content hash",
         show=["work", "store"], focus=["store"], badges={"store": ".git/objects"}),
    step("Blob", "A blob is file content, nothing else", "A **blob** holds the bytes of one file. It has no filename and no permissions. Two files with identical content share one blob.", tag="OBJECT", teaches="Blob = content without a name",
         visual=code("$ echo 'hello' | git hash-object --stdin\nce013625030ba8dba906f756967f9e9ca394464a\n\n$ git cat-file -t ce01362\nblob\n$ git cat-file -p ce01362\nhello", [2, 5])),
    step("Tree", "A tree is a directory listing", "A **tree** maps names and modes to blobs and to other trees. This is where filenames live.", tag="OBJECT", teaches="Tree = names pointing at blobs and trees",
         visual=code("$ git cat-file -p HEAD^{tree}\n100644 blob ce013625...    README.md\n100755 blob 8f2a91c0...    build.sh\n040000 tree 3b18e512...    src", [2, 4])),
    step("Commit", "A commit points at one tree and its parents", "A **commit** records one root tree (the whole project at that moment), its parent commit or commits, who made it, and the message. It stores a snapshot, not a diff. Hashes below are illustrative.", tag="OBJECT", teaches="Commit = snapshot + parents + metadata",
         visual=code("$ git cat-file -p HEAD\ntree 3b18e512dba79e4c8300dd08aeb37f8e728b8dad\nparent 1a410efbd13591db07496601ebc7a059dd55cfe9\nauthor Ada <ada@example.com> 1700000000 +0000\ncommitter Ada <ada@example.com> 1700000000 +0000\n\nAdd build script", [2, 3])),
    step("git add", "git add writes blobs and updates the index", "`git add` hashes the file, writes the blob, and records name → blob in the **index** (the staging area). Nothing is committed yet.", tag="FLOW",
         show=["work", "index", "store"], focus=["work", "index"], flows=[fl("work", "index", token="doc", color="blue")], badges={"index": "name → blob"}),
    step("git commit", "git commit writes a tree and a commit", "`git commit` turns the index into tree objects, writes a commit that points at the root tree and at the previous commit, then moves the current branch to the new commit.", tag="FLOW", teaches="Commit = write tree, write commit, move branch",
         focus=["index", "store", "ref"], flows=[fl("index", "store", token="doc", color="blue"), fl("store", "ref", token="key", color="orange")], badges={"ref": "now the new commit"}),
    QE("Two files in different folders have identical content. How many blobs does Git store for them?", ["Two", "One", "None", "One per folder"], 1, "Blobs are named by content hash and carry no filename, so identical content is one blob referenced by two tree entries."),
   ]),
  lesson("branches", "Branches are pointers", "A branch is a 41-byte file. That is why creating one is instant.", minutes=4, level="Intermediate", steps=[
    step("Ref", "A branch is a file containing one hash", "A branch is a **ref**: a file under `.git/refs/heads/` holding the hash of one commit. Creating a branch writes that file; no project files are copied.", tag="IDEA", teaches="Branch = file with a commit hash",
         visual=code("$ cat .git/refs/heads/main\n1a410efbd13591db07496601ebc7a059dd55cfe9\n\n$ cat .git/HEAD\nref: refs/heads/main", [2, 5])),
    step("HEAD", "HEAD says which branch you are on", "`HEAD` normally contains the name of the current branch. Committing moves that branch forward; HEAD follows because it points at the branch, not at a commit.", tag="IDEA", teaches="HEAD points at the current branch",
         visual=flow([("head", "HEAD", "warn"), ("main", "main", "ok"), ("feat", "feature", "ok"), ("c3", "commit C3"), ("c2", "commit C2"), ("c1", "commit C1")], [("head", "main"), ("main", "c3"), ("feat", "c2"), ("c3", "c2", "parent"), ("c2", "c1", "parent")])),
    step("History", "History is the chain of parents", "There is no separate history file. `git log` starts at a commit and follows `parent` links. A commit no ref can reach is invisible and is eventually garbage-collected.", tag="IDEA", teaches="History = following parent links",
         visual=cards(("🔗", "Linear history", "each commit has one parent"), ("🔀", "Merge commit", "has two or more parents"), ("🗑️", "Unreachable commit", "no ref leads to it; cleaned up later", "warn"))),
    QE("What does `git branch feature` change on disk?", ["Copies the working tree", "Writes one small ref file", "Rewrites every commit", "Creates a new object store"], 1, "It writes .git/refs/heads/feature containing the current commit's hash."),
  ]),
 ])])
# ---------- Incident postmortem (timeline + cause chain, cites a source) ----------
S = [{"id": "postmortem", "title": "支付服务 12 月 3 日故障复盘报告（内部文档）"}]
C = ["postmortem"]
emit({"id": "incident-postmortem", "title": "一次线上事故复盘", "lang": "zh", "icon": "🚨", "accent": "red", "category": ["计算机", "运维"],
      "description": "把一份故障复盘报告编译成可以一步步看的时间线、根因链和改进项。演示用的虚构事故。"},
 [module("incident", "事故经过与根因", [
  lesson("what-happened", "发生了什么", "一次配置变更让支付服务中断了 53 分钟。", minutes=5, level="复盘", steps=[
    step("影响", "53 分钟，约 38% 的支付失败", "12 月 3 日 14:02 到 14:55，支付接口大量超时。报告统计：期间约 38% 的支付请求失败，受影响订单 12,400 笔。", tag="影响", cite=C, teaches="先量化影响，再谈原因",
         visual=bars([("故障时长（分钟）", 53, "53 分钟", "bad"), ("失败请求占比（%）", 38, "38%", "warn")])),
    step("变更", "14:02：一次配置发布", "值班工程师发布了数据库连接池配置。原意是把上限从 50 调到 500，实际提交的值是 **5**。", tag="起点", cite=C,
         visual=code("# payment-service/config.yaml\ndb:\n  pool:\n-   max_connections: 50\n+   max_connections: 5      # 本意是 500", [5])),
    step("时间线", "从告警到恢复", "注意 14:20 的那次回滚：它回滚的是代码，而问题在配置里。", tag="时间线", cite=C, teaches="时间线暴露了走错的那一步",
         visual=timeline([("14:02", "配置发布", "连接池上限被改成 5", "warn"), ("14:05", "延迟告警触发", "P99 延迟超过 3 秒", "bad"), ("14:20", "回滚应用代码", "误判为新版本代码问题，回滚无效", "bad"), ("14:48", "定位到配置", "对比配置发布记录时发现", "warn"), ("14:55", "修正配置并恢复", "连接池改为 500", "ok"), ("16:00", "积压订单处理完毕", None, "ok")])),
    step("28 分钟", "为什么多花了 28 分钟", "14:20 到 14:48 的 28 分钟花在了错误的方向上。配置发布和代码发布是两套系统，告警页面只显示了最近的代码发布。", tag="分析", cite=C, teaches="排查时要看到所有类型的变更",
         visual=cards(("🧭", "误判", "只看到代码发布，没看到配置发布", "bad"), ("🪟", "盲区", "两套发布系统的记录不在同一个页面", "warn"))),
    Q("14:20 的回滚为什么没有效果？", ["回滚太慢", "回滚的是代码，而问题出在配置", "数据库宕机", "流量太大"], 1, "根因是连接池配置，代码版本与此无关。"),
  ]),
  lesson("root-cause", "根因与改进", "一个手误为什么能直达生产环境？", minutes=5, level="复盘", steps=[
    step("根因链", "从手误到中断", "手误只是起点。它能造成中断，是因为后面每一道防线都没有拦住。", tag="根因", cite=C, teaches="根因是失效的防线，不是犯错的人",
         visual=flow([("a", "配置值写成 5", "warn"), ("b", "配置变更无需评审"), ("c", "发布不经过灰度"), ("d", "连接池耗尽，请求排队", "bad"), ("e", "支付接口超时", "bad")], [("a", "b"), ("b", "c"), ("c", "d"), ("d", "e")])),
    step("五问", "连问五个为什么", "报告用“五个为什么”追到流程层面。", tag="方法", cite=C,
         visual=table(["为什么", "回答"], [["支付为什么超时", "数据库连接池耗尽"], ["连接池为什么耗尽", "上限被设为 5"], ["错误值为什么上线", "配置变更没有评审"], ["为什么没有评审", "配置系统未接入评审流程"], ["为什么全量生效", "配置发布没有灰度"]], highlight=[3, 4])),
    step("改进项", "三项改进，各有负责人和期限", "每一项对应根因链上的一环。", tag="行动", cite=C, teaches="改进项要对应根因、有人负责、有期限",
         visual=table(["改进项", "对应环节", "负责人", "期限"], [["配置变更接入评审", "无需评审", "平台组", "12 月 20 日"], ["配置发布支持灰度", "不经灰度", "平台组", "1 月 15 日"], ["告警页合并显示各类变更", "排查盲区", "可观测组", "12 月 31 日"], ["为连接池上限设置合理范围校验", "错误值", "支付组", "12 月 10 日"]])),
    step("不追责", "复盘不追究个人", "报告明确写道：复盘的目的是修正系统，不是追究提交配置的工程师。只有人敢说出真实经过，下一次才能更快。", tag="原则", cite=C,
         visual=quote("问“系统为什么允许这个错误发生”，而不是“谁犯了错”。")),
    Q("以下哪项最符合报告认定的根因？", ["工程师粗心", "配置变更缺少评审和灰度", "数据库性能差", "用户请求太多"], 1, "手误是触发点；它能直达生产并全量生效，是流程缺少防线。"),
  ]),
 ])], sources=S)
# ---------- Onboarding SOP ----------
S = [{"id": "sop", "title": "研发新员工入职流程 v3（内部 SOP）"}]
C = ["sop"]
emit({"id": "onboarding-sop", "title": "新员工入职 SOP", "lang": "zh", "icon": "🧭", "accent": "teal", "category": ["企业知识", "流程"],
      "description": "把一份入职流程文档编译成按天推进的清单、审批流和责任表。演示用的虚构 SOP。"},
 [module("first-month", "入职第一个月", [
  lesson("first-week", "第一周", "五天，从拿到电脑到合并第一个改动。", minutes=4, level="新员工", steps=[
    step("目标", "第一周只有一个目标", "SOP 规定：新员工在第一周结束前**合并一个小改动**。其他所有安排都为这件事服务。", tag="目标", cite=C, teaches="第一周目标：合并第一个改动",
         visual=quote("第一周的成功标准：你的第一个改动已经上线。")),
    step("五天", "每天做什么", "按天推进，前一天的事没做完不进入下一天。", tag="日程", cite=C,
         visual=timeline([("第 1 天", "领设备、开通账号", "邮箱、即时通讯、代码仓库"), ("第 2 天", "信息安全培训", "完成线上课程并通过测验"), ("第 3 天", "搭建开发环境", "按文档在本机跑通项目"), ("第 4 天", "领取入门任务", "由导师挑选一个小改动"), ("第 5 天", "提交并合并", "经导师评审后合并")], 0)),
    step("谁负责", "每件事都有负责人", "新员工不需要自己去找人。每一项都写明了由谁发起、几天内完成。", tag="责任", cite=C, teaches="每一步有明确负责人和时限",
         visual=table(["事项", "负责人", "时限"], [["电脑与工位", "行政", "入职前 1 天"], ["账号开通", "IT", "第 1 天"], ["安全培训", "安全组", "第 2 天"], ["指定导师", "直属经理", "入职前 3 天"], ["入门任务", "导师", "第 4 天"]])),
    step("权限", "申请生产权限的审批流", "生产环境权限不在第一周发放。需要时按下面的流程申请，安全培训未通过则直接驳回。", tag="审批", cite=C, teaches="生产权限以通过安全培训为前提",
         visual=flow([("req", "提交权限申请"), ("train", "安全培训已通过？", "warn"), ("no", "驳回：先完成培训", "bad"), ("mgr", "直属经理审批"), ("sec", "安全组审批"), ("ok", "开通权限，有效期 90 天", "ok")], [("req", "train"), ("train", "no", "否"), ("train", "mgr", "是"), ("mgr", "sec"), ("sec", "ok")])),
    Q("按 SOP，第一周结束时衡量成功的标准是？", ["读完所有文档", "合并了第一个改动", "拿到生产权限", "参加了所有会议"], 1, "SOP 把“合并一个小改动”定为第一周的唯一目标。"),
  ]),
  lesson("first-30", "三十天", "之后三周的检查点。", minutes=3, level="新员工", steps=[
    step("检查点", "三个检查点", "导师每周一次一对一；第 30 天由直属经理做入职回顾。", tag="节奏", cite=C, teaches="每周一对一，30 天回顾",
         visual=timeline([("第 7 天", "导师一对一", "回顾第一周，确认下一个任务"), ("第 14 天", "参与一次值班旁听", "只观察，不处理"), ("第 30 天", "入职回顾", "经理、导师、新员工三方"), ("第 90 天", "试用期评估", None)], 2)),
    step("回顾内容", "入职回顾谈什么", "回顾是双向的：既评估新员工，也收集对入职流程本身的反馈。", tag="回顾", cite=C,
         visual=cards(("✅", "已完成", "合并的改动、熟悉的系统"), ("🧱", "受阻之处", "文档缺失、权限等待"), ("🎯", "下一步", "接下来 60 天的目标"), ("🔁", "流程反馈", "入职流程哪里该改", "ok"))),
    Q("入职回顾在第几天进行？", ["第 7 天", "第 14 天", "第 30 天", "第 90 天"], 2, "SOP 规定第 30 天由经理、导师和新员工三方回顾。"),
  ]),
 ])], sources=S)
# ---------- Bayes ----------
emit({"id": "bayes-theorem", "title": "贝叶斯定理", "lang": "zh", "icon": "🎯", "accent": "purple", "category": ["数学", "概率统计"],
      "description": "检测结果阳性，真的得病的概率是多少？用频数表、公式和可拖动的模型理解贝叶斯定理。"},
 [module("bayes", "从直觉到公式", [
  lesson("test-paradox", "阳性不等于得病", "一个准确率看起来很高的检测，阳性结果却多数是误报。", minutes=6, level="入门", steps=[
    step("问题", "一个检测问题", "某种病的患病率是 1%。检测能查出 90% 的患者（灵敏度），但也会把 9% 的健康人误报为阳性。你的结果是阳性，真的患病的概率是多少？", tag="问题",
         visual=cards(("🧍", "患病率", "1%"), ("🔬", "灵敏度", "患者中 90% 检出阳性"), ("⚠️", "假阳性率", "健康人中 9% 被误报", "warn"))),
    step("数人头", "用 1,000 个人来数", "别用百分比，用人数。1,000 人里有 10 个患者，其中 9 人阳性。990 个健康人里约 89 人被误报。", tag="频数", teaches="把概率换成人数来数",
         visual=table(["", "检测阳性", "检测阴性", "合计"], [["患病", "9", "1", "10"], ["健康", "89", "901", "990"], ["合计", "98", "902", "1,000"]], total=[2], highlight=[0])),
    step("答案", "98 个阳性里只有 9 个真患病", "阳性的人一共 98 个，其中真患病 9 个：概率约 **9.2%**。多数阳性来自健康人，因为健康人的基数大得多。", tag="答案", teaches="基数小的群体，阳性里占比也小",
         visual=bars([("真阳性（患病）", 9, "9 人", "ok"), ("假阳性（健康）", 89, "89 人", "warn")])),
    step("公式", "贝叶斯定理", "刚才数人头的过程，写成公式就是贝叶斯定理：用新证据更新原来的概率。", tag="公式", teaches="后验 = 先验 × 似然 ÷ 证据",
         visual=formula("P(A|B) = P(B|A) × P(A) / P(B)", [("P(A)", "先验：看到证据之前的概率"), ("P(B|A)", "似然：A 成立时出现证据 B 的概率"), ("P(B)", "证据出现的总概率"), ("P(A|B)", "后验：看到证据之后的概率")], "0.9 × 0.01 / (0.9 × 0.01 + 0.09 × 0.99)", "≈ 9.2%")),
    step("动手试", "拖动患病率", "把患病率从 1% 拖到 30%：同一个检测，阳性结果的可信度完全不同。这就是为什么高风险人群的筛查更有意义。", tag="互动", teaches="先验越高，阳性越可信",
         visual=calc([inp("p", "患病率（先验）", 0.1, 50, 1, 0.1, "%"), inp("s", "灵敏度", 50, 100, 90, 1, "%"), inp("f", "假阳性率", 0.5, 30, 9, 0.5, "%")], [out("阳性时患病概率", "p*s/(p*s+(100-p)*f)*100", "%", 1, tone="ok")], ("p", "p*s/(p*s+(100-p)*f)*100", "后验概率 %"))),
    step("再测一次", "第二次阳性：把后验当成新的先验", "第一次阳性后，患病概率是 9.2%。把它当作新的先验，如果第二次独立检测仍为阳性，概率升到约 50%。证据是可以累积的。", tag="更新",
         visual=timeline([("检测前", "1%", "先验"), ("第一次阳性", "约 9.2%", "后验，成为下一次的先验"), ("第二次阳性", "约 50%", "假设两次检测相互独立")], 2)),
    Q("患病率极低时，即使检测很准，阳性结果多数是误报。主要原因是？", ["检测有缺陷", "健康人基数太大，少量误报率也产生很多假阳性", "患者不会被检出", "公式不适用"], 1, "假阳性人数 = 健康人数 × 假阳性率；健康人数远大于患者人数。"),
  ]),
 ])])
