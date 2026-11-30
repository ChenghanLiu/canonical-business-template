"""English/Chinese expected semantics used by offline contracts and live compiler proof."""

PAIRS = [
    ("backend", "A member may cancel only their own pending reservation.", "会员只能取消自己处于待处理状态的预约。",
     [("BACKEND_API", True, True, "UNAUTHORIZED_ACTION")]),
    ("browser", "Members must not see confirmation controls.", "普通会员不得看到确认按钮。",
     [("BROWSER", False, True, "UNAUTHORIZED_ACTION")]),
    ("visual", "Pages must display controls without clipping at a viewport width of 390 pixels.",
     "页面必须在390像素的视口宽度下显示无裁切的控件。",
     [("VISUAL", False, False, "NEGATIVE_BEHAVIOR")]),
    ("composite", "Ordinary members cannot confirm reservations and must not see confirmation controls.",
     "普通会员不能确认预约，也不能看到确认按钮。",
     [("BACKEND_API", True, True, "UNAUTHORIZED_ACTION"), ("BROWSER", False, True, "UNAUTHORIZED_ACTION")]),
    ("language", "The primary navigation must display Simplified Chinese labels.", "主导航必须显示简体中文标签。",
     [("BROWSER", False, False, "NONE")]),
    ("negative", "The system must reject an equipment reservation requesting zero rackets without creating the reservation.", "系统必须拒绝申请零支球拍的器材预约，且不得创建该预约。",
     [("BACKEND_API", True, False, "INVALID_INPUT_OR_TRANSITION")]),
    ("ambiguity", "The system must provide appropriate access.", "系统必须提供适当的访问权限。", []),
    ("unknown", "The system must frobnicate the untyped flux.", "系统必须对未定义的量子咕噜执行咕噜化。", []),
]


def expected_records():
    records = {}
    for name, english, chinese, semantics in PAIRS:
        for text in (english, chinese):
            atoms = []
            for index, (kind, persistence, authorization, negative_type) in enumerate(semantics):
                action = text
                if name == "composite":
                    action = (("普通会员不能确认预约。", "普通会员不能看到确认按钮。") if text == chinese else
                              ("Ordinary members cannot confirm reservations.", "Ordinary members must not see confirmation controls."))[index]
                atoms.append({
                    "sourceQuote": text, "actor": "source actor", "preconditions": [],
                    "observation": {"kind": kind, "trigger": action, "predicate": action,
                                    "persistence": persistence, "authorization": authorization,
                                    "negativeCaseType": negative_type}, "sideEffects": [],
                })
            records[text] = {"obligations": atoms, "ambiguities": [] if atoms else [{
                "sourceQuote": text, "issue": "Observable semantics are undefined.", "impact": "Clarify the expected behavior.",
            }]}
    return records
