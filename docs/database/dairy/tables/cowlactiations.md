---
title: "cowlactiations table"
description: "The primary table for storing records about an individual cow's lactation. We are modeling this table after the [schema:MedicalObservationalStudy](https://sc..."
---

# cowlactiations
Description:

**The primary table for storing records about an individual cow's lactation. We are modeling this table after the [schema:MedicalObservationalStudy](https://schema.org/MedicalObservationalStudy) data model to some degree, for broader compatibility.**

## Columns

|       name      |  type |                                                           comment                                                           |
|-----------------|-------|-----------------------------------------------------------------------------------------------------------------------------|
|     *cadid*     |  text |            This is the unique identifier given to the cow by the Canadian Government that conforms to ISO 11784.            |
|*lactationnumber*|integer|     The order of lactation for any individual cow. This is a sequential number that increments with each new lactation.     |
|   *freshdate*   |  date |                         The date that the cow freshened (gave birth to a calf) and began lactation.                         |
| *conceptiondate*|  date |The date that the cow was successfully bred and conceived a calf. This is typically 9 months before the next freshening date.|
|   *dryoffdate*  |  date |    The date that the cow was dried off and stopped lactating. This is typically 60 days before the next freshening date.    |

## Constraints

This table has no constraints

## Indexes

This table has no index

## Relationships

**References**

None.

**Referenced By**

None.
