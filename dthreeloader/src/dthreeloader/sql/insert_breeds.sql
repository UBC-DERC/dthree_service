INSERT INTO dairy.cattlebreeds (breedname, externalid, synonyms, externaldatabaseid)
VALUES (%s, %s, %s, %s)
ON CONFLICT (externalid, externaldatabaseid) DO NOTHING;
