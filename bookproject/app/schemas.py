from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    loginname: str = Field(min_length=1, max_length=50)
    loginpass: str = Field(min_length=1, max_length=50)
    email: str = Field(min_length=1, max_length=50)


class ActivateRequest(BaseModel):
    activationCode: str = Field(min_length=1)


class LoginRequest(BaseModel):
    loginname: str = Field(min_length=1)
    loginpass: str = Field(min_length=1)


class EmailCodeSendRequest(BaseModel):
    email: str = Field(min_length=3, max_length=100)
    purpose: str = Field(pattern="^(register|login)$")


class EmailCodeRegisterRequest(BaseModel):
    email: str = Field(min_length=3, max_length=100)
    code: str = Field(min_length=6, max_length=6)
    loginname: str = Field(min_length=1, max_length=50)
    loginpass: str = Field(min_length=1, max_length=50)


class EmailCodeLoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=100)
    code: str = Field(min_length=6, max_length=6)


class ChangePasswordRequest(BaseModel):
    uid: str
    oldPassword: str
    newPassword: str = Field(min_length=1)


class UserActionRequest(BaseModel):
    uid: str


class CartAddRequest(BaseModel):
    uid: str
    bid: str
    quantity: int = Field(gt=0)


class CartUpdateRequest(BaseModel):
    uid: str
    quantity: int = Field(gt=0)


class CartBatchDeleteRequest(BaseModel):
    uid: str
    cartItemIds: list[str]


class OrderCreateRequest(BaseModel):
    uid: str
    cartItemIds: list[str] = Field(min_length=1)
    address: str = Field(min_length=1, max_length=1000)


class AdminLoginRequest(BaseModel):
    adminname: str = Field(min_length=1)
    adminpwd: str = Field(min_length=1)


class AdminActionRequest(BaseModel):
    adminId: str


class AdminRefundRequest(AdminActionRequest):
    reason: str = Field(default="闲页 SPACE 沙箱退款", max_length=200)


class AdminCategoryCreateRequest(AdminActionRequest):
    cname: str = Field(min_length=1, max_length=50)
    desc: str = Field(default="", max_length=100)
    orderBy: int = 0


class AdminChildCategoryCreateRequest(AdminCategoryCreateRequest):
    pid: str


class AdminCategoryUpdateRequest(AdminActionRequest):
    cname: str | None = Field(default=None, min_length=1, max_length=50)
    desc: str | None = Field(default=None, max_length=100)
    orderBy: int | None = None


class AdminBookCreateRequest(AdminActionRequest):
    bname: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=50)
    price: float = Field(gt=0)
    currPrice: float = Field(gt=0)
    discount: float = Field(gt=0)
    press: str = Field(min_length=1, max_length=100)
    edition: int = Field(ge=1)
    pageNum: int = Field(ge=1)
    wordNum: int = Field(ge=0)
    printtime: str = Field(min_length=1, max_length=10)
    booksize: int = Field(ge=1)
    paper: str = Field(min_length=1, max_length=50)
    cid: str
    image_w: str = Field(min_length=1, max_length=100)
    image_b: str = Field(min_length=1, max_length=100)
    orderBy: int = 0


class AdminBookUpdateRequest(AdminActionRequest):
    bname: str | None = Field(default=None, min_length=1, max_length=200)
    author: str | None = Field(default=None, min_length=1, max_length=50)
    price: float | None = Field(default=None, gt=0)
    currPrice: float | None = Field(default=None, gt=0)
    discount: float | None = Field(default=None, gt=0)
    press: str | None = Field(default=None, min_length=1, max_length=100)
    edition: int | None = Field(default=None, ge=1)
    pageNum: int | None = Field(default=None, ge=1)
    wordNum: int | None = Field(default=None, ge=0)
    printtime: str | None = Field(default=None, min_length=1, max_length=10)
    booksize: int | None = Field(default=None, ge=1)
    paper: str | None = Field(default=None, min_length=1, max_length=50)
    cid: str | None = None
    image_w: str | None = Field(default=None, min_length=1, max_length=100)
    image_b: str | None = Field(default=None, min_length=1, max_length=100)
    orderBy: int | None = None


class AdminChapterCreateRequest(AdminActionRequest):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=10000)
    sourceUrl: str = Field(default="", max_length=500)
    orderBy: int = 0


class AdminChapterUpdateRequest(AdminActionRequest):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = Field(default=None, min_length=1, max_length=10000)
    sourceUrl: str | None = Field(default=None, max_length=500)
    orderBy: int | None = None


class AIRecommendationRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    likedBooks: list[str] = Field(default_factory=list, max_length=10)
    preferredTopics: list[str] = Field(default_factory=list, max_length=10)
    readingGoal: str | None = Field(default=None, max_length=300)


class AIBookDetailRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    author: str | None = Field(default=None, max_length=100)
    question: str | None = Field(default=None, max_length=500)


class ReadingPreferencesRequest(BaseModel):
    uid: str
    topics: list[str] = Field(default_factory=list, max_length=20)
    moods: list[str] = Field(default_factory=list, max_length=20)
    goal: str = Field(default="", max_length=500)


class ReadingBookRequest(BaseModel):
    uid: str
    bid: str


class ReadingHistoryRequest(ReadingBookRequest):
    action: str = Field(default="preview", min_length=1, max_length=50)
    progressPercent: int = Field(default=0, ge=0, le=100)


class ReadingProgressRequest(ReadingBookRequest):
    progressPercent: int = Field(ge=0, le=100)
    chapterId: str | None = None
    paragraphIndex: int = Field(default=0, ge=0)


class ReadingPositionRequest(ReadingBookRequest):
    chapterId: str
    paragraphIndex: int = Field(default=0, ge=0)


class ReadingBookmarkRequest(ReadingPositionRequest):
    note: str = Field(default="", max_length=500)


class ReadingNoteRequest(ReadingPositionRequest):
    selectedText: str = Field(default="", max_length=1000)
    note: str = Field(default="", max_length=2000)


class ReadingNoteUpdateRequest(BaseModel):
    uid: str
    note: str = Field(max_length=2000)


class ReadingHighlightRequest(ReadingPositionRequest):
    selectedText: str = Field(min_length=1, max_length=1000)
    color: str = Field(default="warm", min_length=1, max_length=30)


class PersonalizedRecommendationRequest(BaseModel):
    uid: str
    query: str | None = Field(default=None, max_length=500)

