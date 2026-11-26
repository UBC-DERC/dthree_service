---
title: "datasetpublications table"
description: "Links DERC related datasets to publications in the literature."
---

# datasetpublications
Description:

**Links DERC related datasets to publications in the literature.**

## Columns

|      name     |type|                                                                                                                                                         comment                                                                                                                                                        |
|---------------|----|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|  *datasetid*  |uuid|A unique internal indentifier for the dataset. This dataset id is used to link to records and objects internally within the database. We use a uuid data type for these records so that the identifier can be located across all data tables (as opposed to an integer, which may be duplicated across multiple tables).|
|*publicationid*|uuid|                                                                                                                             A unique internal identifer for a publication in the database.                                                                                                                             |

## Constraints

|                name                |           type           |                                                  ddl                                                 |                   reference                   |                                         comment                                        |
|------------------------------------|--------------------------|------------------------------------------------------------------------------------------------------|-----------------------------------------------|----------------------------------------------------------------------------------------|
|  datasetpublications_datasetid_fk  |ConstraintType.foreign_key|      FOREIGN KEY (datasetid) REFERENCES datasets(datasetid) ON UPDATE CASCADE ON DELETE CASCADE      |      [datasets](datasets.md) (datasetid)      |             The foreign key referencing the datasets table in the database.            |
|datasetpublications_publicationid_fk|ConstraintType.foreign_key|FOREIGN KEY (publicationid) REFERENCES publications(publicationid) ON UPDATE CASCADE ON DELETE CASCADE|[publications](publications.md) (publicationid)|           The foreign key referencing the publications table in the database.          |
|    datasetpublications_joint_pk    |ConstraintType.primary_key|                                PRIMARY KEY (datasetid, publicationid)                                |                                               |The Primary Key here is the joint datasetid/publicationid key. It shouldn't be repeated.|

## Indexes

This table has no index

## Relationships

**References**

* `datasetid` → [datasets](datasets.md) (`datasetid`)
* `publicationid` → [publications](publications.md) (`publicationid`)

**Referenced By**

None.
