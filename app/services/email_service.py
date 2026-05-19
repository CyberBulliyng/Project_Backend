import aiosmtplib
from email.message import EmailMessage
from app.core.config import settings


async def send_email(to: str, subject: str, body: str):
    msg = EmailMessage()
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body, subtype="html")

    await aiosmtplib.send(
        msg,
        hostname="localhost",
        port=1025,
        start_tls=False
    )

async def send_order_confirmation(email: str, order_id: int, status: str = "created"):
    if status == "created":
        subject = f"Заказ #{order_id} подтверждён"
        body = f"""
        <h2>Спасибо за заказ!</h2>
        <p>Ваш заказ <b>№{order_id}</b> успешно оформлен.</p>
        <p>Мы скоро начнём его обработку 📦</p>
        """
    else:
        status_labels = {
            "processing": "в обработке",
            "shipped": "отправлен",
            "delivered": "доставлен",
            "cancelled": "отменён"
        }
        label = status_labels.get(status, status)
        subject = f"Статус заказа #{order_id} изменён"
        body = f"""
        <h2>Обновление заказа</h2>
        <p>Статус вашего заказа <b>№{order_id}</b> изменён на «{label}».</p>
        """

    await send_email(to=email, subject=subject, body=body)