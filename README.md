Tavor Trail 

IT is a FastAPI service that answer ENGLISH and HEBREW questions using only the store documents, and shows the source it used.

#######################


q1: How much does standard delivery cost, and from what order value is it free?
  expected : Standard delivery costs 25 NIS. It is free for orders above 349 NIS.
  answer   : Standard delivery costs 25 NIS and is free for orders above 349 NIS.
  answerable=True  sources=['en_02_shipping_policy.md']

q2: I am a Summit Club member. How many days do I have to return an item?
  expected : 30 days from delivery. (Non-members have 14 days.)
  answer   : As a Summit Club member, you have 30 days to return an item.
  answerable=True  sources=['en_03_returns_and_refunds.md']

q3: What are the opening hours of the Be'er Sheva branch on a Tuesday?
  expected : 9:30 to 19:00. (The other two branches close at 20:00.)
  answer   : שעות הפתיחה של סניף באר שבע בימים ראשון עד חמישי הן 9:30 עד 19:00.
  answerable=True  sources=['he_01_branches_and_pickup.md']

q4: How much does it cost to rent a two-person tent per day, and what is the minimum rental period?
  expected : 60 NIS per day. The minimum rental period is 2 days.
  answer   : השכרת אוהל זוגי עולה 60 ₪ ליום, ותקופת ההשכרה המינימלית היא 2 ימים.
  answerable=True  sources=['he_04_gear_rental.md']

q5: How much does it cost to replace a zipper at the repair lab?
  expected : 90 NIS. Note: this answer exists only in a Hebrew document.
  answer   : Replacing a zipper costs 90 NIS at the repair lab.
  answerable=True  sources=['he_03_repair_lab.md']

q6: What is the purchase price of the Ridgeline Aravah 2 tent?
  expected : The documents do not say. The system should answer that it does not know and set answerable to false.
  answer   : The provided documents do not contain the purchase price of the Ridgeline Aravah 2 tent.
  answerable=False  sources=[]

(.venv) C:\Users\user\Desktop\tavor-ask>

#################3