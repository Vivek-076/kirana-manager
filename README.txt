Kirana Manager | Local testing guide

Extract the zip to a writable folder. On Windows with Python 3.12 installed,
double-click Start.cmd. Keep its window open. If the browser does not open,
visit http://127.0.0.1:8765/ while the server is running. Stop with Ctrl+C.
No pip packages are needed. Use Start.cmd instead of opening index.html.

Try the PDF example
1. In Lakshmi General Store add 4 kg of Basmati rice. Sign in as Meera,
   then place the ₹380 pickup order.
2. Use the account menu to select Owner · Lakshmi General Store.
   Inventory shows 12 physical, 4 reserved and 8 available. Try a walk-in
   sale of 9. It should fail. The low-stock threshold is 10.
3. In Orders choose Accept, Start packing and Mark ready.
4. Switch back to Meera and open My orders to see pickup details.
5. Return to the owner and confirm collection. Inventory now shows 8, 0, 8.
6. Place another order and cancel it before acceptance, or reject it as
   owner before packing. Available stock should return to 8.
7. Try Admin to register or suspend a store. Each store has a demo owner.
   Use separate tabs for different roles and Refresh to pick up changes.

Testing scope
Use fictional data only. Anyone using this demo can select any role.
Sessions and carts are per browser tab. Carts are shared across demo users
in the same tab per store. Sign in again after restarting the server.
Store data persists in beta.sqlite beside the server. To start fresh,
stop the server, rename beta.sqlite as a backup and use a fresh tab.
QR links are loopback only. Open the printed link on this computer.
Alerts appear on refresh. There is no live messaging or payment processing.
Prices are whole rupees. Quantities are whole units. Platform sales include
collected pickup orders only. Walk-in sales are stock adjustments.
This prototype uses plain JavaScript, Python and a transactional SQLite
snapshot. Production authentication, PostgreSQL schema, migrations,
public hosting and the proposed React/FastAPI stack remain future work.

Run python -B test_beta.py from this folder for isolated API tests.
