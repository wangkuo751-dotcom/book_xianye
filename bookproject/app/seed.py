from sqlalchemy.orm import Session

from app.auth import hash_password
from app.models import Admin, Book, BookChapter, Category, User


CATEGORIES = [
    {"cid": "catpython000000000000000000000001", "cname": "Python", "pid": None, "desc": "Python books", "orderBy": 1},
    {"cid": "catweb00000000000000000000000001", "cname": "Web", "pid": None, "desc": "Web development books", "orderBy": 2},
    {"cid": "catwarm000000000000000000000001", "cname": "温暖治愈", "pid": None, "desc": "适合闲下来慢慢读的温暖书页", "orderBy": 3},
    {"cid": "catlove000000000000000000000001", "cname": "恋爱", "pid": None, "desc": "关于心动、陪伴与亲密关系的阅读", "orderBy": 4},
    {"cid": "catmystery000000000000000000001", "cname": "悬疑", "pid": None, "desc": "推理、悬疑与紧张节奏的书目", "orderBy": 5},
]


BOOKS = [
    {
        "bid": "bookpythonfluent0000000000000001",
        "bname": "Fluent Python",
        "author": "Luciano Ramalho",
        "price": 108.00,
        "currPrice": 86.40,
        "discount": 8.0,
        "press": "O'Reilly",
        "edition": 2,
        "pageNum": 900,
        "wordNum": 600000,
        "printtime": "2024-01-01",
        "booksize": 16,
        "paper": "offset paper",
        "cid": "catpython000000000000000000000001",
        "image_w": "/images/fluent-python-large.jpg",
        "image_b": "/images/fluent-python-small.jpg",
        "isFree": True,
        "previewTitle": "第一章试读：像 Python 一样思考",
        "previewContent": "Python 的魅力不只在语法简洁，更在于它鼓励你用清晰、自然的方式表达想法。本书从数据模型开始，带你理解那些让列表、字典、函数和类变得灵活的底层机制。试读这一章时，可以先关注两个问题：对象如何响应操作，特殊方法为什么能让代码更接近人的直觉。",
        "orderBy": 1,
    },
    {
        "bid": "bookpythoncrash0000000000000001",
        "bname": "Python Crash Course",
        "author": "Eric Matthes",
        "price": 98.00,
        "currPrice": 78.40,
        "discount": 8.0,
        "press": "No Starch Press",
        "edition": 3,
        "pageNum": 552,
        "wordNum": 420000,
        "printtime": "2023-02-01",
        "booksize": 16,
        "paper": "offset paper",
        "cid": "catpython000000000000000000000001",
        "image_w": "/images/python-crash-course-large.jpg",
        "image_b": "/images/python-crash-course-small.jpg",
        "isFree": True,
        "previewTitle": "入门试读：从第一个程序开始",
        "previewContent": "学习编程最好的方式，是尽快写出能运行的小东西。这本书用项目把基础概念串起来，从变量、列表、循环到函数和类，每一步都配合练习。如果你希望边学边做，试读章节会帮助你判断这种节奏是否适合自己。",
        "orderBy": 2,
    },
    {
        "bid": "bookfastapiweb0000000000000001",
        "bname": "FastAPI Web Development",
        "author": "Bill Lubanovic",
        "price": 89.00,
        "currPrice": 71.20,
        "discount": 8.0,
        "press": "O'Reilly",
        "edition": 1,
        "pageNum": 330,
        "wordNum": 260000,
        "printtime": "2024-05-01",
        "booksize": 16,
        "paper": "offset paper",
        "cid": "catweb00000000000000000000000001",
        "image_w": "/images/fastapi-large.jpg",
        "image_b": "/images/fastapi-small.jpg",
        "isFree": True,
        "previewTitle": "接口开发试读：为什么选择 FastAPI",
        "previewContent": "FastAPI 适合快速构建清晰、可维护的 Web API。试读内容会从路由、请求体验证和自动文档讲起，让你看到一个接口从想法到可测试服务的过程。如果你正在做图书系统、后台管理或 AI 服务接入，这类实践会非常贴近真实项目。",
        "orderBy": 3,
    },
    {
        "bid": "bookwarmseapage0000000000001",
        "bname": "面朝大海，春暖花开",
        "author": "海子",
        "price": 0.00,
        "currPrice": 0.00,
        "discount": 0.0,
        "press": "闲页诗歌书架",
        "edition": 1,
        "pageNum": 120,
        "wordNum": 30000,
        "printtime": "2026-07-04",
        "booksize": 32,
        "paper": "digital preview",
        "cid": "catwarm000000000000000000000001",
        "image_w": "/static/covers/warm-sea.jpg",
        "image_b": "/static/covers/warm-sea.jpg",
        "isFree": True,
        "previewTitle": "温暖试读：从一扇向海的窗开始",
        "previewContent": "这不是原诗正文，而是闲页为试读写下的阅读导语：当一个人把目光投向大海，心里也许会慢慢生出春天。适合在安静的午后打开，读一点关于祝福、远方、日常与重新生活的文字。它温暖，但不喧哗，像书页边缘落下的一束光。",
        "orderBy": 4,
    },
    {
        "bid": "bookheartengine00000000000001",
        "bname": "心跳引擎",
        "author": "隔胳呜呜",
        "price": 0.00,
        "currPrice": 0.00,
        "discount": 0.0,
        "press": "闲页原创测试",
        "edition": 1,
        "pageNum": 220,
        "wordNum": 120000,
        "printtime": "2026-07-04",
        "booksize": 32,
        "paper": "digital preview",
        "cid": "catlove000000000000000000000001",
        "image_w": "/static/covers/heart-engine.jpg",
        "image_b": "/static/covers/heart-engine.jpg",
        "isFree": True,
        "previewTitle": "恋爱试读：心动也有自己的频率",
        "previewContent": "这是为个人测试开发准备的原创试读导语：一个害怕表达的人，遇见了总能听懂沉默的人。所谓心跳引擎，不是轰鸣的机械，而是每次靠近时忽然加速的勇气。适合测试恋爱、甜暖、青春和陪伴类推荐效果。",
        "orderBy": 5,
    },
    {
        "bid": "booklittleprince000000000001",
        "bname": "小王子",
        "author": "安托万·德·圣-埃克苏佩里",
        "price": 0.00,
        "currPrice": 0.00,
        "discount": 0.0,
        "press": "闲页经典书架",
        "edition": 1,
        "pageNum": 160,
        "wordNum": 50000,
        "printtime": "2026-07-04",
        "booksize": 32,
        "paper": "digital preview",
        "cid": "catwarm000000000000000000000001",
        "image_w": "/static/covers/little-prince.png",
        "image_b": "/static/covers/little-prince.png",
        "isFree": True,
        "previewTitle": "治愈试读：认真看见一朵花",
        "previewContent": "这是一段原创阅读引导：有些书写给孩子，也写给还没有忘记温柔的大人。试读时可以留意那些关于陪伴、责任、想念和纯真的问题，它们轻轻落下，却能在心里停很久。",
        "orderBy": 6,
    },
    {
        "bid": "bookprideprejudice000000001",
        "bname": "傲慢与偏见",
        "author": "简·奥斯汀",
        "price": 0.00,
        "currPrice": 0.00,
        "discount": 0.0,
        "press": "闲页经典书架",
        "edition": 1,
        "pageNum": 430,
        "wordNum": 210000,
        "printtime": "2026-07-04",
        "booksize": 32,
        "paper": "digital preview",
        "cid": "catlove000000000000000000000001",
        "image_w": "/static/covers/pride-prejudice.png",
        "image_b": "/static/covers/pride-prejudice.png",
        "isFree": True,
        "previewTitle": "恋爱试读：误解之后，才学会靠近",
        "previewContent": "这是一段原创阅读引导：好的爱情故事常常不急着让两个人相爱，而是让他们先看见自己的偏见、骄傲和不安。适合用来测试经典恋爱、人物成长和关系修复类推荐。",
        "orderBy": 7,
    },
    {
        "bid": "bookmiraclegrocery0000000001",
        "bname": "解忧杂货店",
        "author": "东野圭吾",
        "price": 0.00,
        "currPrice": 0.00,
        "discount": 0.0,
        "press": "闲页治愈书架",
        "edition": 1,
        "pageNum": 320,
        "wordNum": 180000,
        "printtime": "2026-07-04",
        "booksize": 32,
        "paper": "digital preview",
        "cid": "catwarm000000000000000000000001",
        "image_w": "/static/covers/miracle-grocery.png",
        "image_b": "/static/covers/miracle-grocery.png",
        "isFree": True,
        "previewTitle": "治愈试读：把烦恼投进夜色里",
        "previewContent": "这是一段原创阅读引导：如果有人愿意认真读完你的烦恼，并回一封温柔的信，生活也许会多一个出口。适合测试治愈、人生选择、温暖群像类推荐。",
        "copyrightStatus": "catalog_only",
        "canReadFullText": False,
        "orderBy": 8,
    },
    {
        "bid": "booktendaysfinale000000000001",
        "bname": "十日终焉",
        "author": "杀虫队队员",
        "price": 59.00,
        "currPrice": 49.00,
        "discount": 8.3,
        "press": "悬疑书架",
        "edition": 1,
        "pageNum": 360,
        "wordNum": 260000,
        "printtime": "2026-07-04",
        "booksize": 32,
        "paper": "digital catalog",
        "cid": "catmystery000000000000000000001",
        "image_w": "/static/covers/ten-days-finale.jpg",
        "image_b": "/static/covers/ten-days-finale.jpg",
        "isFree": False,
        "previewTitle": "悬疑书目：十日倒计时里的终局感",
        "previewContent": "这是一段书目介绍，不引用原作正文。适合放入悬疑分类，用于测试搜索、后台章节维护和推荐标签。",
        "contentSource": "catalog",
        "copyrightStatus": "catalog_only",
        "canReadFullText": False,
        "orderBy": 9,
    },
    {
        "bid": "bookhigashinowhitenight0000001",
        "bname": "白夜行",
        "author": "东野圭吾",
        "price": 69.00,
        "currPrice": 55.00,
        "discount": 8.0,
        "press": "悬疑书架",
        "edition": 1,
        "pageNum": 520,
        "wordNum": 350000,
        "printtime": "2026-07-04",
        "booksize": 32,
        "paper": "digital catalog",
        "cid": "catmystery000000000000000000001",
        "image_w": "/static/covers/white-night.png",
        "image_b": "/static/covers/white-night.png",
        "isFree": False,
        "previewTitle": "东野圭吾悬疑书目：命运与秘密交错",
        "previewContent": "这是一段书目介绍，不引用原作正文。适合用于悬疑分类、作者搜索和推荐测试。",
        "contentSource": "catalog",
        "copyrightStatus": "catalog_only",
        "canReadFullText": False,
        "orderBy": 10,
    },
    {
        "bid": "bookhigashinosuspectx000001",
        "bname": "嫌疑人X的献身",
        "author": "东野圭吾",
        "price": 59.00,
        "currPrice": 47.00,
        "discount": 8.0,
        "press": "悬疑书架",
        "edition": 1,
        "pageNum": 320,
        "wordNum": 220000,
        "printtime": "2026-07-04",
        "booksize": 32,
        "paper": "digital catalog",
        "cid": "catmystery000000000000000000001",
        "image_w": "/static/covers/suspect-x.png",
        "image_b": "/static/covers/suspect-x.png",
        "isFree": False,
        "previewTitle": "东野圭吾悬疑书目：理性背后的情感谜题",
        "previewContent": "这是一段书目介绍，不引用原作正文。适合用于悬疑分类、作者搜索和推荐测试。",
        "contentSource": "catalog",
        "copyrightStatus": "catalog_only",
        "canReadFullText": False,
        "orderBy": 11,
    },
    {
        "bid": "bookhigashinomalice000000001",
        "bname": "恶意",
        "author": "东野圭吾",
        "price": 52.00,
        "currPrice": 42.00,
        "discount": 8.1,
        "press": "悬疑书架",
        "edition": 1,
        "pageNum": 280,
        "wordNum": 190000,
        "printtime": "2026-07-04",
        "booksize": 32,
        "paper": "digital catalog",
        "cid": "catmystery000000000000000000001",
        "image_w": "/static/covers/malice.png",
        "image_b": "/static/covers/malice.png",
        "isFree": False,
        "previewTitle": "东野圭吾悬疑书目：动机比真相更冷",
        "previewContent": "这是一段书目介绍，不引用原作正文。适合用于悬疑分类、作者搜索和推荐测试。",
        "contentSource": "catalog",
        "copyrightStatus": "catalog_only",
        "canReadFullText": False,
        "orderBy": 12,
    },
]


for book in BOOKS:
    book.setdefault("contentSource", "manual")
    book.setdefault("copyrightStatus", "test_only")
    book.setdefault("licenseName", "")
    book.setdefault("licenseUrl", "")
    book.setdefault("sourceUrl", "")
    book.setdefault("canReadFullText", book["cid"] in {"catwarm000000000000000000000001", "catlove000000000000000000000001"})


CHAPTERS = [
    {
        "chapterId": "chapterheartengine000000000001",
        "bid": "bookheartengine00000000000001",
        "title": "第一章：心跳的频率",
        "content": "个人测试章节：林夏第一次听见那段录音时，窗外正在下很小的雨。她把耳机音量调低，却仍然听见自己的心跳一下一下敲在耳边。所谓心跳引擎，不是要把人推向热闹，而是在安静里提醒她，原来靠近一个人也可以很温柔。",
        "wordCount": 98,
        "sourceUrl": "",
        "orderBy": 1,
    },
    {
        "chapterId": "chapterheartengine000000000002",
        "bid": "bookheartengine00000000000001",
        "title": "第二章：把沉默调成暖风",
        "content": "个人测试章节：周予安不擅长说漂亮话。他只是记得林夏怕冷，记得她喝咖啡不加糖，也记得她每次笑起来都会先低头。后来林夏才明白，有些喜欢不急着宣告，它藏在被看见的小事里，慢慢把冬天调成暖风。",
        "wordCount": 92,
        "sourceUrl": "",
        "orderBy": 2,
    },
    {
        "chapterId": "chapterwarmsea00000000000001",
        "bid": "bookwarmseapage0000000000001",
        "title": "第一章：向海的房间",
        "content": "个人测试章节：这是一段用于闲页 SPACE 开发测试的温暖散文，不是原作正文。房间朝向一片想象中的海，桌上有半杯温水和一页没有读完的书。人闲下来时，生活会把声音放轻，让疲惫也有地方坐一坐。",
        "wordCount": 86,
        "sourceUrl": "",
        "orderBy": 1,
    },
    {
        "chapterId": "chapterlittleprince000000001",
        "bid": "booklittleprince000000000001",
        "title": "第一章：给温柔的大人",
        "content": "个人测试章节：这是一段原创阅读练习，不引用正式作品正文。我们在测试一个治愈书屋：当读者打开这页时，系统应该能感觉到他们想慢一点、轻一点，想找一本能陪自己坐一会儿的书。",
        "wordCount": 78,
        "sourceUrl": "",
        "orderBy": 1,
    },
    {
        "chapterId": "chapterpride000000000000001",
        "bid": "bookprideprejudice000000001",
        "title": "第一章：误会也会发芽",
        "content": "个人测试章节：这是一段原创关系故事导语，不引用正式作品正文。两个人第一次见面时都带着一点锋利，像刚下过雨的树枝。后来他们才发现，误会并不总是终点，有时候它只是理解开始发芽的地方。",
        "wordCount": 86,
        "sourceUrl": "",
        "orderBy": 1,
    },
    {
        "chapterId": "chaptermiracle000000000001",
        "bid": "bookmiraclegrocery0000000001",
        "title": "第一章：写给夜晚的回信",
        "content": "个人测试章节：这是一段原创治愈文本，不引用正式作品正文。有人把烦恼写在纸上，像把一盏小灯放进夜色。第二天醒来时，答案也许还没有出现，但他已经知道，自己不是孤零零地站在问题面前。",
        "wordCount": 88,
        "sourceUrl": "",
        "orderBy": 1,
    },
]


USERS = [
    {
        "uid": "userqq316631423600000000000001",
        "loginname": "qq_user",
        "loginpass": "qq123456",
        "email": "3166314236@qq.com",
        "status": True,
        "activationCode": "activationqq316631423600000000000000001",
    },
    {
        "uid": "usertestreader000000000000001",
        "loginname": "test_reader",
        "loginpass": "test123456",
        "email": "test_reader@example.com",
        "status": True,
        "activationCode": "activationtestreader000000000000000001",
    },
    {
        "uid": "usertestguest0000000000000001",
        "loginname": "test_guest",
        "loginpass": "test123456",
        "email": "test_guest@example.com",
        "status": True,
        "activationCode": "activationtestguest0000000000000000001",
    },
]


def seed_initial_data(session: Session) -> None:
    if session.query(Admin).filter_by(adminname="admin").first() is None:
        session.add(Admin(adminId="admin000000000000000000000000001", adminname="admin", adminpwd="admin123"))

    for data in USERS:
        existing = session.get(User, data["uid"])
        values = {**data, "loginpass": hash_password(data["loginpass"])}
        if existing is None:
            session.add(User(**values))
        else:
            for key, value in values.items():
                if key == "loginpass" and existing.loginpass.startswith("pbkdf2_sha256$"):
                    continue
                setattr(existing, key, value)

    for data in CATEGORIES:
        existing = session.get(Category, data["cid"])
        if existing is None:
            session.add(Category(**data))
        else:
            for key, value in data.items():
                setattr(existing, key, value)

    for data in BOOKS:
        existing = session.get(Book, data["bid"])
        if existing is None:
            session.add(Book(**data))
        else:
            for key, value in data.items():
                setattr(existing, key, value)

    for data in CHAPTERS:
        existing = session.get(BookChapter, data["chapterId"])
        if existing is None:
            session.add(BookChapter(**data))
        else:
            for key, value in data.items():
                setattr(existing, key, value)

    session.commit()
