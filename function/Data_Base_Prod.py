import aiosqlite
import asyncio
from function.Parser_Product import get_product
import aiohttp
import random

class Data_Base():
    def __init__(self, session):
        self.database = 'Bot_Product.db'
        self.session = session
    async def create(self):
        async with aiosqlite.connect(self.database) as db:
            await db.execute('CREATE TABLE IF NOT EXISTS price_prod (user_id INTEGER, name_category TEXT, name_prod TEXT, price REAL, URL TEXT)')
            await db.commit()
    async def insert_info(self, user: int, name_cat: str, url: str):
        async with aiosqlite.connect(self.database) as db:
            async with db.execute('SELECT url FROM price_prod WHERE url = ? AND user_id = ?', (url, user)) as cursor:
                result = await cursor.fetchone()
            if not result:
                result = await get_product(url, self.session)
                if isinstance(result, list):
                    await db.execute('INSERT INTO price_prod (user_id, name_category, price, url, name_prod) VALUES (?, ?, ?, ?, ?)', (user, name_cat, result[1], result[2], result[0]))
                    await db.commit()
                else:
                    return result
            else:
                return -3
    async def clear_url(self, name_cat: str, user: int):
        async with aiosqlite.connect(self.database) as db:
            async with db.execute('SELECT name_category FROM price_prod WHERE name_category = ? AND user_id = ?', (name_cat, user,)) as cursor:
                result = await cursor.fetchone()
            if result:
                await db.execute('DELETE FROM price_prod WHERE user_id = ? AND name_category = ?', (user, name_cat,))
                await db.commit()
            else:
                return 0
    async def check(self, user: int, name_cat: int):
        async with aiosqlite.connect(self.database) as db:
            async with db.execute('SELECT name_category FROM price_prod WHERE user_id = ? AND name_category = ?', (user, name_cat,)) as cursor:
                result = await cursor.fetchone()
            if not result:
                return 0
            else:
                return 1
    async def get_price(self, user: int, name_cat: str):
        async with aiosqlite.connect(self.database) as db:
            async with db.execute('SELECT URL, name_prod, price FROM price_prod WHERE user_id = ? AND name_category = ?', (user, name_cat,)) as cursor:
                results = await cursor.fetchall()
            list_price = {}
            for i in results:
                res = await get_product(i[0], self.session)
                if isinstance(res, list):
                    await db.execute('UPDATE price_prod SET price = ? WHERE user_id = ? AND name_category = ? AND URL = ?', (res[1], user, name_cat, i[0]))
                    await db.commit()
                    list_price[res[0]] = float(res[1])
                    await asyncio.sleep(random.choice([2, 3, 4]))
                else:
                    if res == 0:
                        await db.execute('DELETE FROM price_prod WHERE URL = ? AND user_id = ?', (i[0], user,))
                        await db.commit()
                        await asyncio.sleep(random.choice([2, 3, 4]))
                    else:
                        for d in range(3):
                            res = await get_product(i[0], self.session)
                            if not isinstance(res, list):
                                await asyncio.sleep(random.choice([2, 3, 4]))
                            else:
                                await db.execute('UPDATE price_prod SET price = ? WHERE user_id = ? AND name_category = ? AND URL = ?', (res[1], user, name_cat, i[0]))
                                await db.commit()
                                list_price[res[0]] = float(res[1])
                                break
                        if not isinstance(res, list):
                            await db.execute('DELETE FROM price_prod WHERE URL = ? AND user_id = ?', (i[0], user,))
                            await db.commit()
            if list_price:
                sorted = list(list_price.items())
                sorted.sort(key=lambda x: x[-1])
                return f'Наиболее низкая цена на товар: {sorted[0][0]}, цена: {sorted[0][-1]} рублей'
            return 0


# async def session():
#     timeout = aiohttp.ClientTimeout(total=10)
#     async with aiohttp.ClientSession(timeout=timeout) as session:
#         bd = Data_Base(session)
#         # await bd.create()
#         # res = await bd.insert_info(12335, 'Prod', 'https://www.pepper.ru/deals/ssd-netac-nv2000-1tb-m-2-715097')
#         res = await bd.get_price(12335, 'Prod', session)
#         print(res)
#         # print(res)
# # print(asyncio.run(bd.get_price(12345, 'Prod')))
# # print(asyncio.run(bd.create()))
# asyncio.run(session())