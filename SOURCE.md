# Происхождение данных

Автор исходных таблиц — Olist. Карточка набора: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Для этого разбора использована версия из [официального репозитория Olist](https://github.com/olist/work-at-olist-data/tree/master/datasets). Ниже — проверенные Git blob SHA-1 именно использованных файлов.

| Сохранить в raw/ | Git blob SHA-1 |
|---|---|
| [olist_orders_dataset.csv](https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/olist_orders_dataset.csv) | 8133513ba3bcf576837c47aedd7fd81c5bb110fc |
| [olist_customers_dataset.csv](https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/olist_customers_dataset.csv) | 247b44f6c4836b354fb90b89f0fb8927a670fa38 |
| [olist_order_items_dataset.csv](https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/olist_order_items_dataset.csv) | 469094c4785f82d594796efe376fd18fdd1596b4 |

Проверка версии на Windows: `git hash-object --no-filters raw/olist_orders_dataset.csv` (аналогично для остальных файлов). CSV должны сохранять исходные байты. Файлы с другой контрольной суммой требуют сверки версии и переводов строк.

В поставку включены собственные агрегаты по штатам и месяцам покупки, аудит исключений и число входных строк. Идентификаторы заказов и покупателей остаются в исходном наборе. Оригинальные данные распространяет Olist; условия использования указаны в карточке набора. Агрегаты, производные от Olist, доступны на условиях [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
