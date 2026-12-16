import {
  BatchWriteItemCommand,
  DynamoDBClient,
  PutItemCommand,
  QueryCommand,
  type AttributeValue,
} from "@aws-sdk/client-dynamodb";
import type { DdbAttributeValue, DdbStateClient } from "../../mirror-worker/src/state.ts";

export function makeDefaultAwsDdbStateClient(region?: string): DdbStateClient {
  return makeAwsDdbStateClient(new DynamoDBClient(region ? { region } : {}));
}

export function makeAwsDdbStateClient(client: DynamoDBClient = new DynamoDBClient({})): DdbStateClient {
  return {
    async putItem(tableName, item) {
      await client.send(
        new PutItemCommand({
          TableName: tableName,
          Item: item as Record<string, AttributeValue>,
        }),
      );
    },

    async batchWriteItems(tableName, items) {
      for (let i = 0; i < items.length; i += 25) {
        let pending = items.slice(i, i + 25).map((item) => ({
          PutRequest: { Item: item as Record<string, AttributeValue> },
        }));
        for (let attempt = 0; attempt < 5 && pending.length > 0; attempt++) {
          const res = await client.send(
            new BatchWriteItemCommand({
              RequestItems: { [tableName]: pending },
            }),
          );
          const unprocessed = res.UnprocessedItems?.[tableName] ?? [];
          pending = unprocessed
            .filter((r) => Boolean(r.PutRequest?.Item))
            .map((r) => ({ PutRequest: { Item: r.PutRequest!.Item! } }));
          if (pending.length > 0) {
            await new Promise((r) => setTimeout(r, 150 * (attempt + 1)));
          }
        }
      }
    },

    async queryByPk(tableName, pk, opts) {
      const out: Array<Record<string, DdbAttributeValue>> = [];
      let exclusiveStartKey: Record<string, AttributeValue> | undefined;
      for (;;) {
        const res = await client.send(
          new QueryCommand({
            TableName: tableName,
            KeyConditionExpression: "pk = :pk",
            ExpressionAttributeValues: { ":pk": { S: pk } },
            ScanIndexForward: opts?.scanForward ?? true,
            ...(opts?.limit ? { Limit: Math.max(1, opts.limit - out.length) } : {}),
            ...(exclusiveStartKey ? { ExclusiveStartKey: exclusiveStartKey } : {}),
          }),
        );
        for (const item of res.Items ?? []) {
          out.push(item as Record<string, DdbAttributeValue>);
        }
        if (opts?.limit && out.length >= opts.limit) break;
        if (!res.LastEvaluatedKey) break;
        exclusiveStartKey = res.LastEvaluatedKey;
      }
      return out;
    },
  };
}
