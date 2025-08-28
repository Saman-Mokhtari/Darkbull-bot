import logging
import os
from app.database.models import get_session, Transaction, TransactionStatusEnum

async def disapprove_transaction(user_id: int, plan_id: int):
    try:
        session = get_session()

        # آخرین تراکنش PENDING کاربر برای این پلن
        transaction = session.query(Transaction)\
            .filter(
                Transaction.user_id == str(user_id),
                Transaction.plan_id == int(plan_id),
                Transaction.status == TransactionStatusEnum.PENDING
            )\
            .order_by(Transaction.id.desc()).first()

        if not transaction:
            logging.warning(f"No pending transaction found for user_id={user_id} and plan_id={plan_id}")
            return False

        # تغییر وضعیت به REJECTED
        transaction.status = TransactionStatusEnum.REJECTED
        session.commit()

        # حذف فایل عکس از سیستم
        if os.path.exists(transaction.image_path):
            os.remove(transaction.image_path)
        else:
            logging.warning(f"Transaction image not found: {transaction.image_path}")

        return True

    except Exception as e:
        logging.error("Error in disapprove_transaction: %s", e, exc_info=True)
        return False
