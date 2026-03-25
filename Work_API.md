# Начало работы с API

[source](https://developers.sber.ru/docs/ru/gigachat/quickstart/ind-using-api)

В этом разделе вы узнаете как получить токен доступа и начать использовать GigaChat API.

:::tip

Руководство для [юрлиц и ИП](/ru/gigachat/quickstart/legal-using-api).

:::

## Получение ключа авторизации

Перед началом работы нужно сгенерировать ключ авторизации в [проекте GigaChat API](/ru/gigachat/quickstart/ind-create-project).

<AuthData />

Для этого:

1. Откройте проект **GigaChat API** в личном кабинете Studio.
2. В левой панели выберите раздел **Настройки API**.
3. Нажмите кнопку **Получить ключ**.

   <TesterSecretGeneration />

В открывшемся окне скопируйте и сохраните значение поля **Authorization Key**.
Ключ авторизации, отображается только один раз и не хранится в личном кабинете.
При компрометации или утере ключа авторизации вы можете сгенерировать его повторно.

В разделе Настройка API вы также можете сохранить Client ID и Client Secret, чтобы создать ключ авторизации самостоятельно.

## Получение токена доступа

Токен доступа Access token нужен для авторизации запросов к GigaChat API по Bearer-схеме.
Токен получается в обмен на ключ авторизации с помощью запроса <APIMethod type="POST" path="/api/v2/oauth" link="/ru/gigachat/api/reference/rest/post-token" />.
Токен действителен в течение 30 минут.

Пример запроса для получения токена доступа:

<Tabs queryString="tool">
  <TabItem value="curl" label="cURL" default>
    ```sh
    curl -L -X POST 'https://ngw.devices.sberbank.ru:9443/api/v2/oauth' \
    -H 'Content-Type: application/x-www-form-urlencoded' \
    -H 'Accept: application/json' \
    -H 'RqUID: <уникальный_идентификатор_запроса>' \
    -H 'Authorization: Basic <ключ_авторизации>' \
    --data-urlencode 'scope=GIGACHAT_API_PERS'
    ```

    `RqUID` — уникальный идентификатор запроса. Соответствует формату [`uuid4`](https://www.uuidgenerator.net/version4).

    Параметр для журналирования входящих вызовов и разбора инцидентов.
    Для создания уникального идентификатора можно использовать стандартные библиотеки и классы для генерации UUID и GUID.
  </TabItem>

  <TabItem value="python" label="Python">
    Для получения токена вы также можете использовать [Python SDK](/ru/gigachat/guides/using-sdks?lang=py).

    ```py
    from gigachat import GigaChat

    giga = GigaChat(
       credentials="<ключ_авторизации>",
    )

    response = giga.get_token()

    print(response)
    ```
  </TabItem>
</Tabs>

Пример ответа:

```json
{
  "access_token": "<токен_доступа>",
  "expires_at": 1706026848841
}
```

:::note

В [справочной документации](/ru/gigachat/api/reference/rest/post-token) вы найдете подробное описание параметров запроса и ответа.

Также с помощью консоли вы сможете сгенерировать Access token.

:::

Используйте полученный токен доступа для авторизации запросов к GigaChat API.

## Запросы к GigaChat API

import RequestIntro from '/docs/ru/includes/gigachat/_request-intro.mdx';

<RequestIntro />

### Генерация текста и изображений

import TextGeneration from '/docs/ru/includes/gigachat/_text-generation.mdx';

<TextGeneration />

### Создание эмбеддинга

import QuickstartEmbedding from '/docs/ru/includes/gigachat/_quickstart-embedding.mdx';

<QuickstartEmbedding />