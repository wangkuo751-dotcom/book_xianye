from sqlalchemy import Boolean, CHAR, Column, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "t_user"

    uid = Column(CHAR(32), primary_key=True)
    loginname = Column(String(50), nullable=False, unique=True)
    loginpass = Column(String(255), nullable=False)
    email = Column(String(50), nullable=False)
    status = Column(Boolean, nullable=False, default=False)
    activationCode = Column(CHAR(64), nullable=False)

    cart_items = relationship("CartItem", back_populates="user")
    orders = relationship("Order", back_populates="user")


class EmailVerificationCode(Base):
    __tablename__ = "t_email_verification_code"

    codeId = Column(CHAR(32), primary_key=True)
    email = Column(String(100), nullable=False)
    codeHash = Column(String(255), nullable=False)
    purpose = Column(String(20), nullable=False)
    expiresAt = Column(CHAR(19), nullable=False)
    used = Column(Boolean, nullable=False, default=False)
    createdAt = Column(CHAR(19), nullable=False)


class AIRecommendationCache(Base):
    __tablename__ = "t_ai_recommendation_cache"

    cacheId = Column(CHAR(32), primary_key=True)
    uid = Column(CHAR(32), ForeignKey("t_user.uid"), nullable=False)
    cacheKey = Column(CHAR(64), nullable=False, unique=True)
    profileHash = Column(CHAR(64), nullable=False)
    query = Column(String(500), nullable=False, default="")
    resultJson = Column(String(10000), nullable=False)
    createdAt = Column(CHAR(19), nullable=False)


class Category(Base):
    __tablename__ = "t_category"

    cid = Column(CHAR(32), primary_key=True)
    cname = Column(String(50), nullable=False)
    pid = Column(CHAR(32), ForeignKey("t_category.cid"), nullable=True)
    desc = Column(String(100), nullable=False, default="")
    orderBy = Column(Integer, nullable=False, default=0)

    parent = relationship("Category", remote_side=[cid], back_populates="children")
    children = relationship("Category", back_populates="parent")
    books = relationship("Book", back_populates="category")


class Book(Base):
    __tablename__ = "t_book"

    bid = Column(CHAR(32), primary_key=True)
    bname = Column(String(200), nullable=False)
    author = Column(String(50), nullable=False)
    price = Column(Numeric(8, 2), nullable=False)
    currPrice = Column(Numeric(8, 2), nullable=False)
    discount = Column(Numeric(3, 1), nullable=False)
    press = Column(String(100), nullable=False)
    edition = Column(Integer, nullable=False)
    pageNum = Column(Integer, nullable=False)
    wordNum = Column(Integer, nullable=False)
    printtime = Column(CHAR(10), nullable=False)
    booksize = Column(Integer, nullable=False)
    paper = Column(String(50), nullable=False)
    cid = Column(CHAR(32), ForeignKey("t_category.cid"), nullable=False)
    image_w = Column(String(100), nullable=False)
    image_b = Column(String(100), nullable=False)
    isFree = Column(Boolean, nullable=False, default=True)
    previewTitle = Column(String(200), nullable=False, default="")
    previewContent = Column(String(2000), nullable=False, default="")
    contentSource = Column(String(50), nullable=False, default="manual")
    copyrightStatus = Column(String(50), nullable=False, default="test_only")
    licenseName = Column(String(100), nullable=False, default="")
    licenseUrl = Column(String(500), nullable=False, default="")
    sourceUrl = Column(String(500), nullable=False, default="")
    canReadFullText = Column(Boolean, nullable=False, default=False)
    orderBy = Column(Integer, nullable=False, default=0)

    category = relationship("Category", back_populates="books")
    cart_items = relationship("CartItem", back_populates="book")
    order_items = relationship("OrderItem", back_populates="book")
    chapters = relationship("BookChapter", back_populates="book")


class BookChapter(Base):
    __tablename__ = "t_book_chapter"

    chapterId = Column(CHAR(32), primary_key=True)
    bid = Column(CHAR(32), ForeignKey("t_book.bid"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(String(10000), nullable=False)
    wordCount = Column(Integer, nullable=False, default=0)
    sourceUrl = Column(String(500), nullable=False, default="")
    orderBy = Column(Integer, nullable=False, default=0)

    book = relationship("Book", back_populates="chapters")


class CartItem(Base):
    __tablename__ = "t_cartitem"

    cartItemId = Column(CHAR(32), primary_key=True)
    quantity = Column(Integer, nullable=False)
    bid = Column(CHAR(32), ForeignKey("t_book.bid"), nullable=False)
    uid = Column(CHAR(32), ForeignKey("t_user.uid"), nullable=False)
    orderBy = Column(Integer, nullable=False, default=0)

    book = relationship("Book", back_populates="cart_items")
    user = relationship("User", back_populates="cart_items")


class Order(Base):
    __tablename__ = "t_order"

    oid = Column(CHAR(32), primary_key=True)
    ordertime = Column(CHAR(19), nullable=False)
    total = Column(Numeric(10, 2), nullable=False)
    status = Column(Integer, nullable=False)
    address = Column(String(1000), nullable=False)
    uid = Column(CHAR(32), ForeignKey("t_user.uid"), nullable=False)

    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")


class OrderItem(Base):
    __tablename__ = "t_orderitem"

    orderItemId = Column(CHAR(32), primary_key=True)
    quantity = Column(Integer, nullable=False)
    subtotal = Column(Numeric(8, 2), nullable=False)
    bid = Column(CHAR(32), ForeignKey("t_book.bid"), nullable=False)
    bname = Column(String(200), nullable=False)
    currPrice = Column(Numeric(8, 2), nullable=False)
    image_b = Column(String(100), nullable=False)
    oid = Column(CHAR(32), ForeignKey("t_order.oid"), nullable=False)

    book = relationship("Book", back_populates="order_items")
    order = relationship("Order", back_populates="items")


class Admin(Base):
    __tablename__ = "t_admin"

    adminId = Column(CHAR(32), primary_key=True)
    adminname = Column(String(50), nullable=False, unique=True)
    adminpwd = Column(String(50), nullable=False)


class ReadingPreference(Base):
    __tablename__ = "t_reading_preference"

    uid = Column(CHAR(32), ForeignKey("t_user.uid"), primary_key=True)
    topics = Column(String(500), nullable=False, default="")
    moods = Column(String(500), nullable=False, default="")
    goal = Column(String(500), nullable=False, default="")


class ReadingFavorite(Base):
    __tablename__ = "t_reading_favorite"

    favoriteId = Column(CHAR(32), primary_key=True)
    uid = Column(CHAR(32), ForeignKey("t_user.uid"), nullable=False)
    bid = Column(CHAR(32), ForeignKey("t_book.bid"), nullable=False)
    createdAt = Column(CHAR(19), nullable=False)

    book = relationship("Book")


class ReadingHistory(Base):
    __tablename__ = "t_reading_history"

    historyId = Column(CHAR(32), primary_key=True)
    uid = Column(CHAR(32), ForeignKey("t_user.uid"), nullable=False)
    bid = Column(CHAR(32), ForeignKey("t_book.bid"), nullable=False)
    action = Column(String(50), nullable=False)
    progressPercent = Column(Integer, nullable=False, default=0)
    createdAt = Column(CHAR(19), nullable=False)

    book = relationship("Book")


class ReadingProgress(Base):
    __tablename__ = "t_reading_progress"

    progressId = Column(CHAR(32), primary_key=True)
    uid = Column(CHAR(32), ForeignKey("t_user.uid"), nullable=False)
    bid = Column(CHAR(32), ForeignKey("t_book.bid"), nullable=False)
    chapterId = Column(CHAR(32), ForeignKey("t_book_chapter.chapterId"), nullable=True)
    paragraphIndex = Column(Integer, nullable=False, default=0)
    progressPercent = Column(Integer, nullable=False, default=0)
    updatedAt = Column(CHAR(19), nullable=False)

    book = relationship("Book")
    chapter = relationship("BookChapter")


class ReadingBookmark(Base):
    __tablename__ = "t_reading_bookmark"

    bookmarkId = Column(CHAR(32), primary_key=True)
    uid = Column(CHAR(32), ForeignKey("t_user.uid"), nullable=False)
    bid = Column(CHAR(32), ForeignKey("t_book.bid"), nullable=False)
    chapterId = Column(CHAR(32), ForeignKey("t_book_chapter.chapterId"), nullable=False)
    paragraphIndex = Column(Integer, nullable=False, default=0)
    note = Column(String(500), nullable=False, default="")
    createdAt = Column(CHAR(19), nullable=False)

    book = relationship("Book")
    chapter = relationship("BookChapter")


class ReadingNote(Base):
    __tablename__ = "t_reading_note"

    noteId = Column(CHAR(32), primary_key=True)
    uid = Column(CHAR(32), ForeignKey("t_user.uid"), nullable=False)
    bid = Column(CHAR(32), ForeignKey("t_book.bid"), nullable=False)
    chapterId = Column(CHAR(32), ForeignKey("t_book_chapter.chapterId"), nullable=False)
    paragraphIndex = Column(Integer, nullable=False, default=0)
    selectedText = Column(String(1000), nullable=False, default="")
    note = Column(String(2000), nullable=False, default="")
    createdAt = Column(CHAR(19), nullable=False)
    updatedAt = Column(CHAR(19), nullable=False)

    book = relationship("Book")
    chapter = relationship("BookChapter")


class ReadingHighlight(Base):
    __tablename__ = "t_reading_highlight"

    highlightId = Column(CHAR(32), primary_key=True)
    uid = Column(CHAR(32), ForeignKey("t_user.uid"), nullable=False)
    bid = Column(CHAR(32), ForeignKey("t_book.bid"), nullable=False)
    chapterId = Column(CHAR(32), ForeignKey("t_book_chapter.chapterId"), nullable=False)
    paragraphIndex = Column(Integer, nullable=False, default=0)
    selectedText = Column(String(1000), nullable=False, default="")
    color = Column(String(30), nullable=False, default="warm")
    createdAt = Column(CHAR(19), nullable=False)

    book = relationship("Book")
    chapter = relationship("BookChapter")
