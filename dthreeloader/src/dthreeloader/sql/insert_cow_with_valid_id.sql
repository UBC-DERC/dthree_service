INSERT INTO dairy.cows (uniquecowid, validreference, cadid, localcowid, cowschemeid, birthdate)
SELECT id, id, %s, %s, %s, %s
FROM (SELECT uuidv7() AS id) AS new
ON CONFLICT (cadid, localcowid, cowschemeid) DO NOTHING
RETURNING uniquecowid;