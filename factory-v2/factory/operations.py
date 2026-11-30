"""Small lexical floor, not interpretation of arbitrary requirement prose."""
import re
from .checklist import HEADING, FENCE, CONTEXT_HEADINGS

CATEGORIES = ('CREATE', 'READ', 'UPDATE', 'DELETE', 'ACTION')
VERBS = {
    'CREATE': ('新增', '创建', '添加', '提交', '发布'),
    'READ': ('查看', '查询', '浏览'),
    'UPDATE': ('修改', '编辑', '维护', '填写'),
    'DELETE': ('删除',),
    'ACTION': ('启用', '禁用', '审核', '驳回', '取消', '预约', '开始', '结束', '完成', '处理', '发起', '通过'),
}
SCOPE_HEADINGS = CONTEXT_HEADINGS | {'实现边界说明', '技术范围', '约束说明', 'scope constraints'}
NEGATION = re.compile(r'不要求|不需要|无需|不接入|不允许|不可|禁止|不能|不得')
NOUN_SUFFIX = re.compile(r'^(?:的|管理|状态|进度|结果|意见|记录|通知|公告|数量|时间|信息|后)')


def explicit_operations(checklist, requirements):
    scopes, stack, fence = {}, [], None
    for number, text in enumerate(requirements.splitlines(), 1):
        delimiter = FENCE.match(text)
        if fence:
            if delimiter and delimiter[1][0] == fence[0] and len(delimiter[1]) >= len(fence) and not delimiter[2].strip():
                fence = None
            continue
        if delimiter:
            fence = delimiter[1]
            continue
        heading = HEADING.match(text)
        if heading:
            level = len(heading[1])
            title = re.sub(r'^(?:\d+[.)、]|[一二三四五六七八九十]+、)\s*', '', heading[2].strip('*_ '))
            stack = [(n, scoped) for n, scoped in stack if n < level]
            stack.append((level, title.strip('*_ ').casefold() in SCOPE_HEADINGS))
        scopes[number] = any(scoped for _, scoped in stack)
    manifest = {}
    for item in checklist:
        found = set()
        # When a description exists, a noun-like title is not an extra operation.
        lines = item['text'].splitlines()
        text = '\n'.join(lines[1:]) if len(lines) > 1 else re.sub(r'^\d+[.)、]\s*', '', lines[0])
        if not scopes.get(item['line'], False):
            for clause in re.split(r'[。；;，,\n]', text):
                if NEGATION.search(clause) or '自动' in clause:
                    continue
                for operation, verbs in VERBS.items():
                    for verb in verbs:
                        for match in re.finditer(verb, clause):
                            before, after = clause[:match.start()], clause[match.end():]
                            noun_use = (after.startswith('的') or
                                        verb in ('预约', '取消', '完成', '处理', '审核', '通过') and NOUN_SUFFIX.match(after) or
                                        verb == '维护' and after.startswith(('通知', '公告')))
                            if before.endswith(('已', '未', '被', '不')) or noun_use:
                                continue
                            # These often name states/records; require an overt predicate.
                            if verb in ('预约', '取消', '完成', '处理', '通过') and not (
                                not before.strip() or re.search(r'(?:可以|能够|支持|允许|进行|并|可|及|和)\s*$', before)
                            ):
                                continue
                            if verb == '通过' and not before.strip():
                                continue  # "through ..." is not unambiguously approval.
                            found.add(operation)
        manifest[item['id']] = [op for op in CATEGORIES if op in found]
    return manifest
