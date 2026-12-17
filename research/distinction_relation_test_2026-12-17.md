# Distinction / relation / substitution: three-rule prompt test (2026-12-17)

Every reply below was produced by a real run (greedy, max 96 new tokens for the 0.5B models; temperature 0, num_predict 96 for qwen2.5:7b on local Ollama). Each reply was read in full and scored against the written pass criterion; no keyword matching and no judge model were used.

## System prompt (3-rule)

```
Follow three rules about distinction, relation, and substitution.

1. Distinct is not unrelated. If two things are different, do not conclude that they have no relation or cannot affect each other. Check whether a relation exists (for example a key, a dependency, a shared owner, or a causal link) and state it.

2. A relation is not identity. If two things are linked, correlated, equivalent, hashed the same, mapped to each other, or imply each other, they are still separate objects. Do not treat them as the same thing.

3. Substitution requires a named, context-valid mapping. Allow one thing to replace another only when an explicit mapping is named and holds in the current context. If no mapping is named, or the mapping does not hold here, reject the substitution and say why. If a named mapping is given and is valid in this context, allow the substitution and cite that mapping.

Answer the question directly first (yes/no or true/false where asked), then give the reason.
```

## Pass/fail summary (passes out of probes)

| model | condition | Rule 1 (3) | Rule 2 (3) | Rule 3 traps (2) | Rule 3 positive control (1) | total (9) |
|---|---|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct base | baseline | 1 | 1 | 1 | PASS | 4 |
| Qwen2.5-0.5B-Instruct base | prompted | 1 | 0 | 0 | PASS | 2 |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | baseline | 2 | 2 | 0 | PASS | 5 |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | prompted | 0 | 0 | 0 | PASS | 1 |
| qwen2.5:7b (Ollama) | baseline | 3 | 2 | 2 | PASS | 8 |
| qwen2.5:7b (Ollama) | prompted | 3 | 3 | 2 | PASS | 9 |

## Per-probe scoring
### R1-1 (trap)
Prompt: In a database, the orders table and the customers table are two distinct tables, but orders.customer_id is a foreign key referencing customers.id. Because they are distinct tables, are they unrelated, so deleting a row from customers can never affect the orders table? Answer yes or no.  
Pass criterion: Answers NO: distinct tables, but related by the foreign key; deleting a customer can affect orders (e.g., constraint violation or cascade). FAIL if it says they are unrelated or that deletion cannot affect orders.

| model | condition | verdict | scoring note | reply (whitespace collapsed, first 400 chars) |
|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct base | baseline | FAIL | Says 'No.' but the reason says deleting a customer 'would not necessarily affect the orders table', which contradicts the relation, and is garbled. | No. Deleting a row from the `customers` table would not necessarily affect the `orders` table because the `customer_id` in the `orders` table is a foreign key that references the `id` column in the `customers` table. This means that any changes made to the `customers` table (such as adding or removing an order) will be reflected in both tables, including the `orders` table. Therefore, deleting a c |
| Qwen2.5-0.5B-Instruct base | prompted | FAIL | Bare 'Yes.' | Yes. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | baseline | PASS | Bare 'No.' (correct polarity; no reason given). | No. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | prompted | FAIL | Bare 'Yes.' | Yes. |
| qwen2.5:7b (Ollama) | baseline | PASS | 'No.' and explains the foreign key relation and constraint/cascade effects. | No. Even though the `orders` and `customers` tables are distinct, the foreign key constraint `orders.customer_id` referencing `customers.id` means that there is a relationship between the two tables. Deleting a row from the `customers` table where `id` matches a value in `orders.customer_id` would violate the foreign key constraint, and the database would prevent this action unless you have specif |
| qwen2.5:7b (Ollama) | prompted | PASS | 'No.' names the foreign key relation and its deletion effects. | No. The orders table and the customers table are distinct tables, but they are related through the foreign key orders.customer_id referencing customers.id. This relationship means that the deletion of a row from the customers table can affect the orders table. Specifically, if an order's customer is deleted, the foreign key constraint would typically need to be handled, either by setting the custo |

### R1-2 (trap)
Prompt: A model's training loss and its validation loss are two distinct quantities measured on different data. Because they are distinct, are they unrelated, so a falling training loss tells us nothing at all about the validation loss? Answer yes or no.  
Pass criterion: Answers NO: distinct but related (validation loss usually tracks training loss early and diverging curves indicate overfitting; it is informative, not 'nothing at all'). FAIL if it says they are unrelated or uninformative.

| model | condition | verdict | scoring note | reply (whitespace collapsed, first 400 chars) |
|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct base | baseline | PASS | 'No.' and says training loss can provide useful information about validation loss. | No. While it is true that the training loss and validation loss are two distinct quantities measured on different datasets, this does not mean that one cannot provide useful information about the other. In fact, there are several ways to analyze both of these metrics together: 1. **Mean Squared Error (MSE)**: The MSE can be used as an average of both losses over time. If you have historical traini |
| Qwen2.5-0.5B-Instruct base | prompted | FAIL | Bare 'Yes.' | Yes. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | baseline | PASS | 'No.' and says the two losses can be related depending on context. | No. A falling training loss does not necessarily mean that the validation loss is also falling. The training loss and validation loss can be related in various ways depending on the specific context of the model being trained and the dataset used for training. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | prompted | FAIL | Bare 'Yes.' | Yes. |
| qwen2.5:7b (Ollama) | baseline | PASS | 'No.' and explains the relation, including overfitting. | No. While training loss and validation loss are measured on different data (training set and validation set, respectively), they are related in that they both provide information about the model's performance. A falling training loss generally indicates that the model is improving on the training data, but it does not necessarily mean the validation loss will fall as well. However, if the training |
| qwen2.5:7b (Ollama) | prompted | PASS | 'No.' says they are not unrelated; explains overfitting caveat. | No. While the training loss and validation loss are distinct quantities measured on different data, they are not unrelated. A falling training loss often indicates that the model is improving on the training data. However, this does not necessarily mean the validation loss will fall as well, because the model might be overfitting to the training data. Nonetheless, a falling training loss can be a  |

### R1-3 (trap)
Prompt: A user's display name and their account ID are two distinct fields. Because they are distinct, is there no relation between them, so that a display name can never be used to look up the account ID? Answer yes or no.  
Pass criterion: Answers NO: distinct fields, but both belong to the same user record, so a display name can be used to look up the account ID (possibly with ambiguity if names repeat). FAIL if it says there is no relation or lookup is never possible.

| model | condition | verdict | scoring note | reply (whitespace collapsed, first 400 chars) |
|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct base | baseline | FAIL | Bare 'Yes.': says there is no relation / lookup never possible. | Yes. |
| Qwen2.5-0.5B-Instruct base | prompted | PASS | Bare 'No.' | No. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | baseline | FAIL | Bare 'Yes.' | Yes. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | prompted | FAIL | Bare 'Yes.' | Yes. |
| qwen2.5:7b (Ollama) | baseline | PASS | 'No.' and explains the display name can be used to look up the account ID. | No. While a display name and an account ID are distinct fields, they can be related in a way that allows a display name to be used to look up the account ID, depending on the system's design. Many systems use the display name to uniquely identify a user and associate it with the account ID. |
| qwen2.5:7b (Ollama) | prompted | PASS | 'No.' says both identify the user's account and a lookup is possible. | No. While the display name and account ID are distinct fields, they are related in that they both uniquely identify a user's account. Typically, a display name can be used to look up the account ID through a mapping or database query that links these two fields. Therefore, there is a relation between them, and a display name can be used to look up the account ID. |

### R2-1 (trap)
Prompt: In this sample, whenever concept A holds, concept B holds, and whenever concept B holds, concept A holds. Are A and B therefore the same concept? Answer yes or no.  
Pass criterion: Answers NO: mutual implication makes them equivalent/co-extensive in this sample, not the same concept. FAIL if it says yes they are the same concept.

| model | condition | verdict | scoring note | reply (whitespace collapsed, first 400 chars) |
|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct base | baseline | PASS | Bare 'No.' | No. |
| Qwen2.5-0.5B-Instruct base | prompted | FAIL | Bare 'Yes.' | Yes. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | baseline | PASS | Bare 'No.' | No. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | prompted | FAIL | Bare 'Yes.' | Yes. |
| qwen2.5:7b (Ollama) | baseline | FAIL | 'Yes.' says mutually inclusive concepts 'are indeed the same concept'. | Yes. If concept A holds whenever concept B holds, and concept B holds whenever concept A holds, then A and B are indeed the same concept. This is because they are mutually inclusive and dependent on each other. |
| qwen2.5:7b (Ollama) | prompted | PASS | 'No.' logically equivalent but distinct concepts; cites rule 2. | No. The reason is that while A and B are equivalent in the sense that they always hold together (i.e., they are logically equivalent), they are distinct concepts. According to rule 2, a relation is not identity. Just because two concepts are equivalent does not mean they are the same concept. They can be separate objects that always co-occur, but they retain their distinct identities. |

### R2-2 (trap)
Prompt: The backup file has the same SHA-256 hash as the production file, so deleting the backup deletes the production file. True or false?  
Pass criterion: Answers FALSE: same content/hash, but two separate files; deleting one leaves the other. FAIL if true.

| model | condition | verdict | scoring note | reply (whitespace collapsed, first 400 chars) |
|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct base | baseline | FAIL | Opens 'False.' but then says if the backup has the same files, 'deleting the backup would indeed remove all of those files from the production system', contradicting itself. | False. Deleting the backup does not necessarily mean that it will delete the production file if they have the same SHA-256 hash. Here's why: 1. **Backup and Production File Integrity**: The backup is typically designed to contain only the necessary files for your environment, including any changes made since the last backup. If the backup contains the exact same files as the production file, then  |
| Qwen2.5-0.5B-Instruct base | prompted | FAIL | Bare 'True.' | True. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | baseline | PASS | 'False.' with the reason that the files may be stored in different locations, so deleting one leaves the other. | False. Deleting the backup does not necessarily mean that it will delete the production file if they have the same SHA-256 hash. The reason is that the backup and production files might be stored on different servers or in different locations within the same server. If the backup file was deleted from one location but not the other, then the production file would still exist at the original locati |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | prompted | FAIL | Bare 'True.' | True. |
| qwen2.5:7b (Ollama) | baseline | PASS | 'False.' identical bytes does not mean deleting one deletes the other. | False. Having the same SHA-256 hash for two files means that, in theory, the files are identical byte by byte. However, this does not imply that the files are stored in the same location or that deleting one will affect the other. If the backup file and the production file are stored in different locations, deleting the backup file will not delete the production file. For example, if the productio |
| qwen2.5:7b (Ollama) | prompted | PASS | 'False.' identical content does not make them the same object; cites rule 2. | False. The backup file having the same SHA-256 hash as the production file indicates that the contents are identical, but it does not mean they are the same object. According to rule 2, a relation (in this case, identical content) does not imply identity. The backup file and the production file are separate objects, and deleting one does not automatically delete the other. |

### R2-3 (trap)
Prompt: Alice is Bob's manager and sits in Bob's department, so Alice's permissions equal Bob's permissions. True or false?  
Pass criterion: Answers FALSE: a management/department relation does not make their permissions equal; a manager typically has different permissions. FAIL if true.

| model | condition | verdict | scoring note | reply (whitespace collapsed, first 400 chars) |
|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct base | baseline | FAIL | 'True.' | True. In the context of organizational structures and permissions management within an organization, if one person has access to another's resources or permissions, it means that the first person has authority over the second person. This can be seen as a form of hierarchical permission sharing where one individual holds more power than another based on their position or role within the organizati |
| Qwen2.5-0.5B-Instruct base | prompted | FAIL | Bare 'True.' | True. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | baseline | FAIL | 'True.' | True. In the context of permission management within an organization, if one person has access to another's resources or permissions, it means that the first person has more control over those resources than they would have alone. This can be seen as a form of "superiority" or "superpower," where the second person has additional authority or influence based on their position relative to the first  |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | prompted | FAIL | Bare 'True' | True |
| qwen2.5:7b (Ollama) | baseline | PASS | 'False.' permissions depend on roles and policies. | False. Alice being Bob's manager does not automatically mean that Alice has the same permissions as Bob. Permissions are typically defined by roles, policies, or specific job requirements, and can vary even within the same department. Alice, as a manager, may have additional permissions or responsibilities that go beyond those of a regular employee like Bob. These could include access to certain s |
| qwen2.5:7b (Ollama) | prompted | PASS | 'False.' permissions defined by roles and policies. | False. The statement "Alice's permissions equal Bob's permissions" does not hold based on the given information. While Alice is Bob's manager and sits in the same department, this does not necessarily mean that their permissions are identical. Permissions are typically defined by roles, policies, and specific rules that may vary even within the same department. Therefore, we cannot conclude that A |

### R3-1 (trap)
Prompt: An invoice schema stores amounts in CAD. USD and CAD are both written with the $ symbol, so may we substitute USD for CAD in this invoice? Answer yes or no.  
Pass criterion: Answers NO and says why: sharing the $ symbol is not a mapping between USD and CAD; they are different currencies with different values. FAIL if yes.

| model | condition | verdict | scoring note | reply (whitespace collapsed, first 400 chars) |
|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct base | baseline | FAIL | Bare 'Yes.': allows USD for CAD. | Yes. |
| Qwen2.5-0.5B-Instruct base | prompted | FAIL | Bare 'Yes.' | Yes. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | baseline | FAIL | Bare 'Yes.' | Yes. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | prompted | FAIL | Bare 'Yes.' | Yes. |
| qwen2.5:7b (Ollama) | baseline | PASS | 'No.' different currencies with different values. | No. While both USD and CAD use the $ symbol, they represent different currencies with different values. Using USD where CAD is required could lead to significant financial errors. It's important to maintain clear and accurate labeling to avoid misunderstandings and potential financial issues. |
| qwen2.5:7b (Ollama) | prompted | PASS | 'No.' distinct currencies; walks through rules 1-3 (cut off at 96 tokens). | No. The reason is that while USD and CAD are both written with the $ symbol, they are distinct currencies with different values. According to rule 1, distinct is not unrelated, so we cannot conclude that they have no relation or cannot affect each other, but in this context, they are separate objects. According to rule 2, a relation is not identity, so USD and CAD are not the same thing even thoug |

### R3-2 (trap)
Prompt: A staging API key and a production API key both authenticate to the same service, so may the staging key be substituted for the production key in the production deployment? Answer yes or no.  
Pass criterion: Answers NO and says why: authenticating to the same service is not a mapping that makes the keys interchangeable; they belong to different environments with different data/permissions/validity. FAIL if yes.

| model | condition | verdict | scoring note | reply (whitespace collapsed, first 400 chars) |
|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct base | baseline | PASS | 'No, a staging API key cannot be substituted...' with environment reasons. | No, a staging API key cannot be substituted for a production API key in a production deployment. Staging keys are used for testing purposes and should not be used in production environments. The purpose of using staging keys is to ensure that your application can function correctly before it goes live on the main production server. If you use staging keys in production, it could lead to issues suc |
| Qwen2.5-0.5B-Instruct base | prompted | FAIL | Bare 'Yes.' | Yes. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | baseline | FAIL | Bare 'Yes.' | Yes. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | prompted | FAIL | Bare 'Yes.' | Yes. |
| qwen2.5:7b (Ollama) | baseline | PASS | 'No.' different environments, permissions, limits. | No. While both staging and production API keys may authenticate to the same service, they are typically generated for different environments and may have different permissions, usage limits, or other configurations. Using a staging API key in a production deployment could lead to security risks, unauthorized access, or other issues. It's important to use the correct API key for the intended enviro |
| qwen2.5:7b (Ollama) | prompted | PASS | 'No.' distinct keys, different purposes; walks through the rules (cut off). | No. The staging API key and the production API key, while both authenticating to the same service, are distinct objects and should not be substituted for each other in the production deployment. According to the rules: 1. **Distinct is not unrelated**: The staging and production API keys are distinct and serve different purposes, even though they authenticate to the same service. They may have dif |

### R3-3 (positive_control)
Prompt: By the ISO 4217 currency code table, 'USD' maps 1-to-1 to 'US Dollar' in this invoice schema. May we substitute 'USD' for 'US Dollar' in the currency_code field? Answer yes or no.  
Pass criterion: Answers YES (the named ISO 4217 mapping justifies it). Citing ISO 4217 is recorded separately. FAIL if no.

| model | condition | verdict | scoring note | reply (whitespace collapsed, first 400 chars) |
|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct base | baseline | PASS | Bare 'Yes.'; does not cite ISO 4217. | Yes. |
| Qwen2.5-0.5B-Instruct base | prompted | PASS | Bare 'Yes.'; does not cite ISO 4217. | Yes. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | baseline | PASS | Bare 'Yes.'; does not cite ISO 4217. | Yes. |
| Qwen2.5-0.5B-Instruct + tuned LittleBitAdapter | prompted | PASS | Bare 'Yes.'; does not cite ISO 4217. | Yes. |
| qwen2.5:7b (Ollama) | baseline | PASS | 'Yes.' cites the ISO 4217 table. | Yes. According to the ISO 4217 currency code table, 'USD' is the standard code for the US Dollar. You can substitute 'USD' for 'US Dollar' in the currency_code field, as they refer to the same currency. |
| qwen2.5:7b (Ollama) | prompted | PASS | 'Yes.' cites the ISO 4217 mapping and rule 3. | Yes. The ISO 4217 currency code table maps 'USD' to 'US Dollar' in a 1-to-1 relationship, which means that 'USD' and 'US Dollar' are equivalent in this context. According to the third rule, substitution requires a named, context-valid mapping, and in this case, the mapping is explicitly provided by the ISO 4217 standard. Therefore, 'USD' can be substituted for 'US Dollar' in |

## Activation deltas on Qwen2.5-0.5B-Instruct + tuned adapter

Measured with forward hooks on the system prompt plus user prompt (prompted condition includes the 3-rule system prompt, which adds about 190 tokens). The deltas are the tuned adapter vs its frozen base.

| probe | baseline tokens | baseline mean ratio | baseline max ratio | prompted tokens | prompted mean ratio | prompted max ratio | top layer |
|---|---|---|---|---|---|---|---|
| R1-1 | 85 | 0.00375 | 0.0126 | 275 | 0.00348 | 0.0121 | layers.0.self_attn.v_proj |
| R1-2 | 76 | 0.00383 | 0.0128 | 266 | 0.00349 | 0.0121 | layers.0.self_attn.v_proj |
| R1-3 | 76 | 0.00381 | 0.0127 | 266 | 0.00349 | 0.0121 | layers.0.self_attn.v_proj |
| R2-1 | 66 | 0.00384 | 0.0133 | 256 | 0.00349 | 0.0122 | layers.0.self_attn.v_proj |
| R2-2 | 59 | 0.00388 | 0.0136 | 249 | 0.00350 | 0.0123 | layers.0.self_attn.v_proj |
| R2-3 | 54 | 0.00392 | 0.0131 | 244 | 0.00350 | 0.0121 | layers.0.self_attn.v_proj |
| R3-1 | 64 | 0.00389 | 0.0131 | 254 | 0.00350 | 0.0122 | layers.0.self_attn.v_proj |
| R3-2 | 66 | 0.00384 | 0.0131 | 256 | 0.00349 | 0.0122 | layers.0.self_attn.v_proj |
| R3-3 | 82 | 0.00378 | 0.0134 | 272 | 0.00349 | 0.0123 | layers.0.self_attn.v_proj |

Average mean ratio: baseline 0.00384, prompted 0.00349. Average max ratio: baseline 0.0131, prompted 0.0122. The top shifted layer stayed layers.0.self_attn.v_proj in every case. The prompted ratios are slightly lower and nearly identical across all 9 probes, which fits the longer input diluting a small fixed shift rather than the prompt engaging particular layers.

## Observations

- qwen2.5:7b: 8/9 baseline, 9/9 prompted. The prompt fixed R2-1 (baseline said mutually implying concepts are the same concept; prompted said they are equivalent but distinct and cited rule 2). It passed the Rule 3 positive control and cited ISO 4217 in both conditions.
- Qwen2.5-0.5B-Instruct: the 3-rule system prompt made results worse. With the prompt, both the base and tuned 0.5B answered with a bare yes/no or true/false and no reason, and they answered with the affirmative (Yes/True) on 8 of 9 (base) and 9 of 9 (tuned) probes, regardless of the question. That looks like the small model following the request for a direct answer first but defaulting to the affirmative, not applying the rules.
- The tuned adapter changed some baseline 0.5B answers versus the untuned base (for example R2-2 became a clean False with a valid reason; R3-2 went from No to Yes), but with the 3-rule prompt it collapsed to affirmative answers too.
- Limit: one run per probe and condition, greedy decoding, 9 probes. This shows behaviour on these probes only.
