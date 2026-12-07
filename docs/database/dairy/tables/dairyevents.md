---
title: "dairyevents table"
description: "The primary table for storing records about an individual dairy event. We are modeling this table after the [schema:Event](https://schema.org/Event) data mod..."
---

# dairyevents
Description:

**The primary table for storing records about an individual dairy event. We are modeling this table after the [schema:Event](https://schema.org/Event) data model to some degree, for broader compatibility.**

## Columns

|       name       |    type   |                                                                                                                                                              comment                                                                                                                                                              |
|------------------|-----------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|     *eventid*    |    uuid   |                                                                                            The primary key for the dairyevents table. This is a unique identifier for each event, and is used to link to other tables in the database.                                                                                            |
|    *eventtype*   |    text   |                                   The type of event that occurred. This should be a controlled vocabulary, but we don't have one yet. At minimum it should include: birth, insemination, dry off, calving, death, treatment, heat and other events that are recorded in dairycomp or dairyplan.                                   |
|*eventdescription*|    text   |                                                                                                       A description of the event. This is a free text field that can be used to provide additional context about the event.                                                                                                       |
|     *source*     |    text   |                                                                                                      The source of the event type. This is a free text field that can be used to provide additional context about the event.                                                                                                      |
|   *datecreated*  |timestamptz|                                 The date this entry was created. This field is used for the purposes of tracking changes across the database, and supporting reproducibility of data and data models, by allowing users to "roll back" or search for the impacts of new changes or data additions.                                |
|  *datemodified*  |timestamptz|The date of the most recent record modification. This column does not identify how the record was changed, although this should be a central element of the data model. At present we are implementing the toolset, and providing the opportunity to see that a record was modified, not neccessarily how that record was modified.|

## Constraints

This table has no constraints

## Indexes

This table has no index

## Relationships

**References**

None.

**Referenced By**

None.
