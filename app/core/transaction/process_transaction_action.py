import logging
from app.database.models import get_session, Transaction, TransactionStatusEnum
from app.core.user.approve_user import approve_user
from app.core.user.disapprove_user import disapprove_user
from app.utils.get_setting import get_setting

async def process_transaction_action(context, transaction_id: int, action: str):
    try:
        session = get_session()
        transaction = session.query(Transaction).filter_by(id=transaction_id).first()

        if not transaction:
            logging.warning(f"Transaction not found with id={transaction_id}")
            return

        if transaction.status != TransactionStatusEnum.PENDING:
            return

        # حذف پیام از گروه ادمین مشخص
        if transaction.admin_message_id:
            try:
                await context.bot.delete_message(
                    chat_id=int(get_setting('PAYMENT_REVIEW_GROUP_ID')),
                    message_id=transaction.admin_message_id
                )
            except Exception as e:
                logging.warning(f"Failed to delete admin message: {e}")

        # اقدام اصلی
        if action == "approve":
            await approve_user(context, transaction.user_id, transaction.plan_id)
        elif action == "reject":
            await disapprove_user(context, transaction.user_id, transaction.plan_id)

    except Exception as e:
        logging.error("Error in process_transaction_action: %s", e, exc_info=True)
