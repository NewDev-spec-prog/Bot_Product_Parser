import aiohttp
from bs4 import BeautifulSoup
import asyncio

async def get_product(url: str, session):
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36'}
    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        try:
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    text = await response.text()
                    soup = BeautifulSoup(text, 'html.parser')
                    status = soup.find('div', class_='rounded-md bg-white dark:bg-background-btn-dark mb-2 flex items-center justify-center h-[40px] text-sm p-1 text-primary-text-light dark:text-primary-text-dark')
                    if status:
                        name = soup.find('title').text.replace('| Pepper', '').strip()
                        price = soup.find('div', class_='md:text-[28px] text-2xl font-bold text-primary mr-2').text.replace(' ', '').replace('₽', '').replace(',', '.')
                        result = [name, price, url]
                        return result
                    else:
                        return 0
                else:
                    return 1
        except (TimeoutError, aiohttp.client_exceptions.InvalidUrlClientError, aiohttp.client_exceptions.ClientConnectorDNSError) as error:
            if isinstance(error, TimeoutError):
                return -1
            else:
                return -2
# print(asyncio.run(get_product('https://web.telegram.org/k/#@searcher_pro_duct_bot')))