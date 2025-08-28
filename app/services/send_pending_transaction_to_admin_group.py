import datetime
import logging
import jdatetime
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from app.database.models import (
    get_session, Transaction, Plan, Course,
    User, License, TransactionStatusEnum
)
from app.utils.get_setting import get_setting

async def send_pending_transaction_to_admin_group(context, user_id: int):
    try:
        session = get_session()

        # دریافت آخرین تراکنش Pending کاربر
        transaction = session.query(Transaction)\
            .filter(Transaction.user_id == str(user_id), Transaction.status == TransactionStatusEnum.PENDING)\
            .order_by(Transaction.id.desc()).first()

        if not transaction:
            logging.warning(f"No pending transaction found for user_id={user_id}")
            return

        # واکشی اطلاعات کاربر، پلن، کورس
        user = session.query(User).filter(User.user_id == str(user_id)).first()
        plan = session.query(Plan).filter(Plan.id == transaction.plan_id).first()
        course = session.query(Course).filter(Course.id == plan.course_id).first() if plan else None

        if not user or not plan:
            logging.warning(f"User, Plan or Course not found for transaction_id={transaction.id}")
            return

        # تاریخ میلادی و شمسی با فرمت
        now_gregorian = datetime.datetime.now().strftime('%Y %B %d - %H:%M')
        now_jalali = jdatetime.datetime.now().strftime('%Y %B %d - %H:%M')

        # بررسی تخفیف
        discounted_price_text = ''
        if transaction.discount_code and transaction.discount_amount:
            discounted_price = round(plan.price * (1 - transaction.discount_amount / 100), 2)
            discounted_price_text = (
                f"\n<blockquote>💸 کد تخفیف: {transaction.discount_code} ({transaction.discount_amount}٪)</blockquote>"
                f"\n<blockquote>💰 قیمت بعد از تخفیف: {format(discounted_price, ',')} دلار</blockquote>"
            )

        # بررسی وضعیت لایسنس برای همین دوره
        user_license = session.query(License)\
            .filter(License.user_id == user.user_id, License.course_id == plan.course_id)\
            .order_by(License.id.desc()).first()

        if user_license:
            license_status_text = (
                f"<blockquote>تمدید اشتراک کاربر قبلی</blockquote>"
                f"<blockquote>شناسه لایسنس: {user_license.license_id}</blockquote>"
            )
        else:
            license_status_text = "<blockquote> کاربر جدید برای این دوره - ساخت لایسنس جدید</blockquote>"

        # پیام ارسالی به ادمین
        caption = f"""
🆕 <b>تراکنش جدید برای بررسی</b>

📚 <b>دوره:</b>
<blockquote>{course.name if course else '-'}</blockquote>

📦 <b>پلن:</b>
<blockquote>{plan.name}</blockquote>

💵 <b>قیمت:</b>
<blockquote>{format(plan.price, ',')} دلار</blockquote>{discounted_price_text}

📅 <b>تاریخ ارسال:</b>
<blockquote>میلادی: {now_gregorian}</blockquote>
<blockquote>شمسی: {now_jalali}</blockquote>

👤 <b>کاربر:</b>
<blockquote>نام: {user.first_name or '-'} {user.last_name or '-'}</blockquote>
<blockquote>یوزرنیم: @{user.user_name or 'بدون نام کاربری'}</blockquote>
<blockquote>آی‌دی: {user.user_id}</blockquote>

📄 <b>وضعیت لایسنس برای این دوره:</b>
{license_status_text}
        """.strip()

        # دکمه تایید/رد برای ادمین
        admin_approval_keyboard = [
            [
                InlineKeyboardButton('✅ تایید', callback_data=f'approve_tx_{transaction.id}'),
                InlineKeyboardButton('❌ رد', callback_data=f'reject_tx_{transaction.id}')
            ],
        ]
        admin_approval_markup = InlineKeyboardMarkup(admin_approval_keyboard)

        # ارسال عکس فیش و پیام به گروه ادمین
        with open(transaction.image_path, 'rb') as photo_file:
            sent_msg = await context.bot.send_photo(
                chat_id=int(get_setting('PAYMENT_REVIEW_GROUP_ID')),
                photo=photo_file,
                caption=caption,
                reply_markup=admin_approval_markup,
                parse_mode=ParseMode.HTML
            )

            # ذخیره message_id برای حذف یا پیگیری بعدی
            session.query(Transaction).filter(Transaction.id == transaction.id).update({
                'admin_message_id': sent_msg.message_id
            })
            session.commit()

    except Exception as e:
        logging.error("Error in send_pending_transaction_to_admin_group: %s", e, exc_info=True)
