import os
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.utils import executor
from jinja2 import Template

# Включение логирования ошибок
logging.basicConfig(level=logging.INFO)

# Укажите ваш токен от @BotFather ниже между кавычками
API_TOKEN = '8819681262:AAEj14MGHLYZBj6BIR4_f1F1lRxC0hFm6rM'

bot = Bot(token=API_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)

# Определение шагов опроса (FSM)
class InvoiceStates(StatesGroup):
    choose_store = State()
    order_number = State()
    customer_name = State()
    product_info = State()
    shipping_address = State()
    billing_address = State()
    product_image = State()

# Вшитый чистый шаблон HTML без строчки Color
HTML_TEMPLATE_CODE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Order Confirmation</title>
    <style>
        body {
            font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
            color: #000000;
            background-color: #ffffff;
            margin: 0;
            padding: 0;
            -webkit-text-size-adjust: 100%;
            -ms-text-size-adjust: 100%;
        }
        table {
            border-collapse: collapse;
            width: 100%;
        }
        .container {
            max-width: 600px;
            margin: 0 auto;
            padding: 40px 20px;
        }
        .logo-header {
            text-align: center;
            font-family: "Times New Roman", Times, serif;
            font-size: 26px;
            letter-spacing: 4px;
            font-weight: bold;
            text-transform: uppercase;
            padding-bottom: 40px;
        }
        .text-main {
            font-size: 12px;
            line-height: 1.6;
            color: #333333;
            margin-bottom: 20px;
        }
        .text-main a {
            color: #000000;
            text-decoration: underline;
        }
        .section-title {
            font-size: 12px;
            font-weight: bold;
            letter-spacing: 1px;
            text-transform: uppercase;
            padding-top: 30px;
            padding-bottom: 15px;
            border-bottom: 1px solid #ffffff;
        }
        .table-headers th {
            font-size: 11px;
            font-weight: bold;
            letter-spacing: 1px;
            text-transform: uppercase;
            text-align: left;
            padding-bottom: 10px;
        }
        .product-row td {
            font-size: 11px;
            line-height: 1.5;
            vertical-align: top;
            padding-bottom: 20px;
        }
        .product-desc {
            font-weight: bold;
        }
        .product-details {
            color: #666666;
            font-weight: normal;
        }
        .totals-table td {
            font-size: 11px;
            padding-bottom: 5px;
        }
        .total-bold {
            font-weight: bold;
            font-size: 12px;
        }
        .address-table td {
            font-size: 11px;
            line-height: 1.5;
            width: 50%;
            vertical-align: top;
            padding-top: 15px;
        }
        .footer-banner {
            text-align: center;
            padding-top: 40px;
            padding-bottom: 30px;
        }
        .footer-banner img {
            width: 100%;
            max-width: 415px;
            height: auto;
            display: inline-block;
            border: 0;
        }
        .social-icons {
            text-align: center;
            padding-top: 40px;
        }
        .social-icons img {
            width: 20px;
            margin: 0 8px;
            opacity: 0.7;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="logo-header">LOUIS VUITTON</div>
        <div class="text-main">
            Dear {{ customer_salutation }},<br><br>
            We are pleased to confirm that your order {{ order_number }} has been received and is being processed.<br>
            A confirmation email will be sent to notify you when your order has been shipped. 
            To track the status of your order, please visit your <a href="#">My LV account</a>.<br><br>
            Please note if your order includes more than one product, it may be shipped in several packages and delivered on separate days.<br><br>
            To learn about preserving your item, please access the <a href="#">Product Care Page</a>.
        </div>

        <div class="section-title">ORDER DETAILS</div>

        <table>
            <tr class="table-headers">
                <th style="width: 15%;">PRODUCT</th>
                <th style="width: 50%;">DESCRIPTION</th>
                <th style="width: 15%; text-align: center;">QUANTITY</th>
                <th style="width: 20%; text-align: right;">PRICE</th>
            </tr>
            <tr class="product-row">
                <td>
                    <img src="{{ product_image_url }}" width="60" height="60" alt="product" style="display:block; border:0; object-fit: cover; border-radius: 4px;">
                </td>
                <td>
                    <div class="product-desc">{{ product_name }}</div>
                    <div class="product-details">
                        Product ID : {{ product_id }}<br>
                        Material : {{ material }}
                    </div>
                </td>
                <td style="text-align: center;">{{ quantity }}</td>
                <td style="text-align: right;">{{ price }} {{ currency }}</td>
            </tr>
        </table>

        <table class="totals-table" style="border-top: 1px solid #eeeeee; padding-top: 15px;">
            <tr>
                <td>SUBTOTAL</td>
                <td style="text-align: right;">{{ subtotal }} {{ currency }}</td>
            </tr>
            <tr>
                <td>Delivery : {{ delivery_info }}</td>
                <td style="text-align: right;">{{ delivery_cost }} {{ currency }}</td>
            </tr>
            <tr>
                <td>Tax</td>
                <td style="text-align: right;">{{ tax }} {{ currency }}</td>
            </tr>
            <tr class="total-bold">
                <td style="padding-top: 10px;">Total</td>
                <td style="text-align: right; padding-top: 10px;">{{ total }} {{ currency }}</td>
            </tr>
        </table>

        <table class="address-table">
            <tr>
                <td style="font-weight: bold;">Shipping Address</td>
                <td style="font-weight: bold;">Billing Address</td>
            </tr>
            <tr>
                <td>{{ shipping_address }}</td>
                <td>{{ billing_address }}</td>
            </tr>
        </table>

        <div class="text-main" style="margin-top: 30px;">
            Should you require additional information, please contact our Client Services at {{ store_phone }}. Our client advisors will be pleased to assist you.
        </div>

        <div class="text-main" style="margin-top: 30px;">
            We look forward to continuing our journey together soon!<br>
            Warm regards, <a href="#">Louis Vuitton Client Services</a><br>
            Call us: {{ store_phone }}
        </div>

        <div class="footer-banner">
            <a href="#">
                <img src="https://i.ibb.co/S7W3rrH2/cover-8-thumb-banner.jpg" alt="Louis Vuitton">
            </a>
        </div>

        <div class="social-icons">
            <a href="#"><img src="https://cdn-icons-png.flaticon.com/24/733/733579.png" alt="Twitter"></a>
            <a href="#"><img src="https://cdn-icons-png.flaticon.com/24/2111/2111463.png" alt="Instagram"></a>
            <a href="#"><img src="https://cdn-icons-png.flaticon.com/24/1384/1384060.png" alt="YouTube"></a>
        </div>
    </div>
</body>
</html>"""

@dp.message_handler(commands=['start', 'new_invoice'], state='*')
async def start_invoice(message: types.Message, state: FSMContext):
    await state.finish()
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add("🇦🇪 Dubai Store", "🇪🇺 Europe Store")
    await message.answer("✨ Starting new Louis Vuitton Invoice generation.\nPlease select the store region:", reply_markup=markup)
    await InvoiceStates.choose_store.set()

@dp.message_handler(state=InvoiceStates.choose_store)
async def process_store(message: types.Message, state: FSMContext):
    if message.text == "🇦🇪 Dubai Store":
        await state.update_data(store_phone="+971 800 884 8866", currency="AED", tax="0")
    elif message.text == "🇪🇺 Europe Store":
        await state.update_data(store_phone="+XXX XXX XXXX", currency="EUR", tax="0")
    else:
        await message.answer("Please use the buttons provided.")
        return
    await message.answer("📌 Step 1: Enter Order Number\n(e.g., A56277701988):", reply_markup=types.ReplyKeyboardRemove())
    await InvoiceStates.order_number.set()

@dp.message_handler(state=InvoiceStates.order_number)
async def process_order_number(message: types.Message, state: FSMContext):
    await state.update_data(order_number=message.text.strip())
    await message.answer("📌 Step 2: Enter Customer Salutation & Name\n(e.g., Ms. Zhanbyrova):")
    await InvoiceStates.customer_name.set()

@dp.message_handler(state=InvoiceStates.customer_name)
async def process_customer_name(message: types.Message, state: FSMContext):
    await state.update_data(customer_salutation=message.text.strip())
    await message.answer(
        "📌 Step 3: Enter Product details separated by commas\n"
        "Format: Name, ID, Material, Price\n"
        "Example: Onthego GM, M45320, Monogram, 13300"
    )
    await InvoiceStates.product_info.set()

@dp.message_handler(state=InvoiceStates.product_info)
async def process_product_info(message: types.Message, state: FSMContext):
    try:
        parts = [p.strip() for p in message.text.split(',')]
        if len(parts) < 4:
            raise ValueError
        
        await state.update_data(
            product_name=parts[0],
            product_id=parts[1],
            material=parts[2],
            price=parts[3],
            subtotal=parts[3],
            total=parts[3],
            quantity="1",
            delivery_info="Free Delivery - Estimated delivery date 18.06.2026 (3 days)",
            delivery_cost="0"
        )
        await message.answer("📌 Step 4: Enter Shipping Address\nUse Shift+Enter for new lines:")
        await InvoiceStates.shipping_address.set()
    except ValueError:
        await message.answer("❌ Wrong format! Please enter exactly like this:\nName, ID, Material, Price")

@dp.message_handler(state=InvoiceStates.shipping_address)
async def process_shipping_address(message: types.Message, state: FSMContext):
    formatted_address = message.text.strip().replace('\n', '<br>')
    await state.update_data(shipping_address=formatted_address)
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add("Same as Shipping Address")
    await message.answer("📌 Step 5: Enter Billing Address:", reply_markup=markup)
    await InvoiceStates.billing_address.set()

@dp.message_handler(state=InvoiceStates.billing_address)
async def process_billing_address(message: types.Message, state: FSMContext):
    data = await state.get_data()
    if message.text == "Same as Shipping Address":
        await state.update_data(billing_address=data['shipping_address'])
    else:
        formatted_address = message.text.strip().replace('\n', '<br>')
        await state.update_data(billing_address=formatted_address)
        
    await message.answer("📌 Final Step: Please send the Product Image (as a Photo):", reply_markup=types.ReplyKeyboardRemove())
    await InvoiceStates.product_image.set()

@dp.message_handler(content_types=['photo'], state=InvoiceStates.product_image)
async def process_product_image(message: types.Message, state: FSMContext):
    await message.answer("⏳ Processing your data and rendering the document...")
    
    # Ссылка-заглушка на время тестов
    await state.update_data(product_image_url="https://via.placeholder.com/60x60")
    
    user_data = await state.get_data()
    
    template = Template(HTML_TEMPLATE_CODE)
    final_html = template.render(user_data)
    
    html_filename = f"invoice_{user_data['order_number']}.html"
    with open(html_filename, "w", encoding="utf-8") as f:
        f.write(final_html)
        
    with open(html_filename, "rb") as file:
        await message.answer_document(file, caption="✅ HTML Invoice code successfully generated!")
        
    os.remove(html_filename)
    await state.finish()

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)
