# Журнал рев’ю

## ЛР3

- https://github.com/meerreelly/engineering-culture-2026/pull/19#pullrequestreview-6321966609
  Після переходу на словник список замість типу клієнта спричиняє `TypeError`,
  тому запропонував зберегти початкову суму без знижки та додати перевірки
  порогів знижки й вартості доставки після промокоду.

- https://github.com/annamazurok/engineering-culture-2026-kn41-mazurok/pull/16#pullrequestreview-6322043526
  Виявив, що пошук ставки для `customer_type=[]` спричиняє `TypeError`, і запропонував
  перевірити знижку окремо для кожної позиції та розрахунок доставки після промокоду.
