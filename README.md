Tavor Trail 

IT is a FastAPI service that answer ENGLISH and HEBREW questions using only the store documents, and shows the source it used.

#######################
q1: How much does standard delivery cost, and from what order value is it free?
  expected doc: en_02_shipping_policy.md
  0.871  en_02_shipping_policy.md  |  Shipping Policy > Delivery inside Israel > Standard delivery
  0.864  en_03_returns_and_refunds.md  |  Returns and Refunds > Exchanges
  0.851  en_02_shipping_policy.md  |  Shipping Policy > International delivery

q2: I am a Summit Club member. How many days do I have to return an item?
  expected doc: en_03_returns_and_refunds.md
  0.935  en_03_returns_and_refunds.md  |  Returns and Refunds > Return window
  0.871  en_04_warranty.md  |  Warranty > Proof of purchase
  0.864  en_03_returns_and_refunds.md  |  Returns and Refunds > How to return an item

q3: What are the opening hours of the Be'er Sheva branch on a Tuesday?
  expected doc: he_01_branches_and_pickup.md
  0.896  he_01_branches_and_pickup.md  |  סניפים, שעות פתיחה ואיסוף עצמי > שעות פתיחה
  0.842  he_01_branches_and_pickup.md  |  סניפים, שעות פתיחה ואיסוף עצמי > הסניפים שלנו
  0.841  he_01_branches_and_pickup.md  |  סניפים, שעות פתיחה ואיסוף עצמי > חניה

q4: How much does it cost to rent a two-person tent per day, and what is the minimum rental period?
  expected doc: he_04_gear_rental.md
  0.898  he_04_gear_rental.md  |  השכרת ציוד > מחירון
  0.841  he_03_repair_lab.md  |  מעבדת התיקונים > מחירון
  0.817  he_04_gear_rental.md  |  השכרת ציוד > איחור בהחזרה

q5: How much does it cost to replace a zipper at the repair lab?
  expected doc: he_03_repair_lab.md
  0.838  en_04_warranty.md  |  Warranty > What it does not cover
  0.826  en_03_returns_and_refunds.md  |  Returns and Refunds > Return shipping cost
  0.817  en_04_warranty.md  |  Warranty > How to make a claim

q6: What is the purchase price of the Ridgeline Aravah 2 tent?
  expected doc: None
  0.885  en_06_tent_care_guide.md  |  Tent Care Guide > Ridgeline Aravah 2 at a glance
  0.874  en_01_company_overview.md  |  About Tavor Trail Gear > The Ridgeline brand
  0.854  en_06_tent_care_guide.md  |  Tent Care Guide

#################3