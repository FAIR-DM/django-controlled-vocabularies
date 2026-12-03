# Feature Specification: Choose concepts from several vocabularies in one field

**Feature Branch**: `019-choose-concepts-by-vocabulary`

**Created**: 2026-12-03

**Status**: Draft

**Input**: Issue [#268](https://github.com/FAIR-DM/django-controlled-vocabularies/issues/268): "A generic concept field, such as `keywords`, can take concepts from several vocabularies. On a form it is one search box over all of them, so a person can't tell which vocabulary a concept comes from, and a developer can't ask for one concept from this vocabulary and several from that one."

**Serves**: G2 (one-field consumption: one database field fed from several vocabularies, each chosen in its own terms) · **Roadmap**: R3 · **Issue**: #268

> Scope note: this adds one form field, `ConceptsByVocabularyField`, that a developer declares on a form by hand. It fills one existing multi-concept field from a separate search box per vocabulary. The design was tried out on the branch `prototype-vocabulary-inputs` (#267), and the maintainer's decisions recorded there are taken as agreed. **Out of scope:** any change to the model fields or to how they build their own form fields; filling a single-concept model field; styling the boxes, which is the project's job (django-mvp-forms is to provide styled boxes for its users); a box per collection or per branch rather than per vocabulary.

## Clarifications

### Session 2026-12-03 (from the prototype)

Decisions the maintainer took while the prototype was built. Each is integrated into the requirement it decides.

- **Q: Does the package style the boxes?** → A: No. It draws plain markup and makes the mechanics work: which vocabulary a box searches, what it saves, where its errors go. A project styles the markup or overrides its template, and a form library such as django-mvp-forms supplies styled boxes. Integrated into FR-011.
- **Q: How does a developer change one box?** → A: By declaring that box's form field, keyed by its vocabulary, the way Django's `MultiValueField` takes its sub-fields. One way covers how many concepts the box takes, its label, its help text, whether it is required and its widget. A box the developer does not declare takes everything from its vocabulary. Integrated into FR-004 to FR-008.
- **Q: What is a box's help text when the developer gives none?** → A: The vocabulary's definition. Django's default help text is the empty string, so the empty string means "use the definition". `help_text=False` shows none. Integrated into FR-006.
- **Q: Where does an error about one box show?** → A: Under that box, not at the top of the field, and once. An empty required box names itself: "Choose a concept in Main method." Integrated into FR-008 and FR-009.

### Session 2026-12-03 (coverage scan)

Ambiguities the structured scan raised, answered from the prototype and the existing fields.

- **Q: Is the field tied to a model field?** → A: No. A developer declares it on a form under the name of the model field it fills. On a model form it finds that model field by name, saves to it, and reads its existing restriction. On a plain form it returns the chosen concepts. Integrated into FR-001 and FR-003.
- **Q: A record already holds concepts no box can show. Does saving the form drop them?** → A: No. A box can only remove what it shows, so concepts from a vocabulary the form does not list, and every concept after the first in a box that takes one, are saved back unchanged. Integrated into FR-010.
- **Q: The model field accepts only some vocabularies, and the form lists another. What happens?** → A: The box offers nothing, so no form can fail on save, and `manage.py check` warns the developer, naming the form, the vocabulary and the model field. A warning rather than an error, because the form still works for every other box. Integrated into FR-012.
- **Q: Does a required box stop the form in the browser?** → A: No. The search box hides the element the browser would check, so a browser check stops the form with nothing on screen. The field reports the empty box when the form is submitted. Integrated into FR-009.
- **Q: Is a vocabulary the database doesn't hold refused?** → A: No. Forms are built when a project's code is imported, before any vocabulary can be, so refusing would stop a fresh install starting. The box is labelled with the URI and offers nothing. Integrated into FR-013.
- **Q: When is the whole field required?** → A: When any of its boxes is, unless the developer says otherwise. When every box is empty and the field is required, the field reports it in Django's usual way, at the field. Integrated into FR-007.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A developer gives a concept field a search box per vocabulary (Priority: P1)

A developer has a generic `keywords` field that takes concepts from a disciplines vocabulary, a methods vocabulary and a regions vocabulary. They declare one form field listing the three vocabularies. The form then shows three search boxes, in that order, each labelled with its vocabulary's name, showing its definition and searching only its own vocabulary. On save, every box's choices go into `keywords` together, and nothing the record held that the form couldn't show is lost. If they list a vocabulary the model field doesn't accept, `manage.py check` tells them.

**Why this priority**: It is the feature. Every other story changes one box of what this one draws.

**Independent Test**: Declare the field on a model form over a model whose concept field holds concepts from three vocabularies, one of them unlisted. Render the form, confirm one labelled box per listed vocabulary holding its own concepts, submit changes to two boxes, and confirm the saved field holds the new choices plus the unlisted vocabulary's concept.

**Acceptance Scenarios**:

1. **Given** a form field listing three vocabularies, **When** the form is drawn, **Then** it draws one box per vocabulary in the listed order, each labelled with its vocabulary's name and described by its definition.
2. **Given** a vocabulary whose definition is missing, **When** its box is drawn, **Then** it shows the vocabulary's description, or nothing when it has neither.
3. **Given** a vocabulary with definitions in several languages, **When** the form is drawn in one of them, **Then** the box shows the definition in that language.
4. **Given** a box, **When** a person searches in it, **Then** it offers concepts of its own vocabulary only, and only those the model field accepts.
5. **Given** a record whose field holds concepts from the listed vocabularies, **When** its form is drawn, **Then** each concept sits in its own vocabulary's box.
6. **Given** choices in several boxes, **When** the form is saved, **Then** the model field holds every choice, each once.
7. **Given** a record holding a concept from a vocabulary the form does not list, **When** the form is saved, **Then** that concept is still held.
8. **Given** a form field naming a vocabulary the database does not hold yet, **When** the form is drawn, **Then** its box is labelled with the vocabulary's URI and offers nothing, and nothing fails.
9. **Given** a model form whose field lists a vocabulary its model field does not accept, **When** `manage.py check` runs, **Then** it warns, naming the form, the vocabulary and the model field.
10. **Given** a plain form that is not a model form, **When** it is cleaned, **Then** the field returns the chosen concepts.
11. **Given** a form drawn and submitted with no change, **When** the form is asked whether the field changed, **Then** it says no.

---

### User Story 2 - A developer sets up one box by declaring its field (Priority: P1)

The same developer wants one main method, not several, labelled "Main method" and required, and the regions box to explain itself in their own words. They pass the field for each of those vocabularies, keyed by the vocabulary: a single-concept field for methods with a label and `required=True`, a multi-concept field for regions with its own help text. Every box they don't declare keeps its vocabulary's name and definition. If they want no help text under a box, they pass `help_text=False`. If they want their own styled box, they pass a field whose widget is their own.

**Why this priority**: A field with one box per vocabulary but no say over any box only fits the case where every vocabulary is treated alike. The maintainer's design rests on this way of changing a box.

**Independent Test**: Declare the field with a single-concept, labelled, required field for one vocabulary and a help-text field for another. Confirm the first box takes one concept and shows the label, the second shows the help text, the third keeps its vocabulary's name and definition, and an empty first box stops the form with an error naming it.

**Acceptance Scenarios**:

1. **Given** a single-concept field declared for a vocabulary, **When** its box is drawn, **Then** it takes one concept, while the model field can still hold several from that vocabulary.
2. **Given** a declared field with a label, **When** its box is drawn, **Then** the box shows that label instead of the vocabulary's name.
3. **Given** a declared field with help text, **When** its box is drawn, **Then** the box shows that text instead of the vocabulary's definition.
4. **Given** a declared field left with the default help text, **When** its box is drawn, **Then** the box shows the vocabulary's definition.
5. **Given** a declared field with `help_text=False`, **When** its box is drawn, **Then** the box shows no help text.
6. **Given** a required declared field, **When** the form is submitted with that box empty and another box filled, **Then** the form is refused with an error naming the box.
7. **Given** a required declared field with its own message for an incomplete value, **When** that box is left empty, **Then** that message is shown.
8. **Given** a declared field whose widget is the developer's own, **When** its box is drawn, **Then** it uses that widget and still searches only its vocabulary.
9. **Given** a declared field for a vocabulary the field does not list, **When** the form field is built, **Then** it is refused, naming the vocabulary.
10. **Given** a declared field that is not a concept field, **When** the form field is built, **Then** it is refused.
11. **Given** a record holding two concepts from a vocabulary whose box takes one, **When** the form is saved untouched, **Then** both concepts are still held.

---

### User Story 3 - A person filling in the form sees each box's errors under it (Priority: P2)

A person filling in a dataset form chooses disciplines and regions but leaves the required main method empty, and saves. The form comes back with "Choose a concept in Main method." under the main method box, not at the top of the keywords field, and the box is marked as the one at fault for a screen reader. What they chose in the other boxes is still there.

**Why this priority**: Without it, the field works but its errors read as belonging to the whole group of boxes, so a person has to work out which box is wrong. It comes after the two developer stories because a field with no required box never reaches it.

**Independent Test**: Render a form with a required box, submit it with that box empty and another filled, and confirm the error appears inside the empty box's markup, once, linked to the box for assistive technology, with the other box's choice kept.

**Acceptance Scenarios**:

1. **Given** an empty required box and a filled one, **When** the form is submitted, **Then** the error is drawn with the empty box and not in the field's own error list.
2. **Given** the same submission, **When** the form's errors are read in code, **Then** the error is among them.
3. **Given** a box with an error, **When** it is drawn, **Then** it is marked invalid and linked to its error text for assistive technology.
4. **Given** a required box, **When** the form is drawn, **Then** nothing in the browser stops the form being submitted with that box empty.
5. **Given** a required field with every box empty, **When** the form is submitted, **Then** the field reports that it is required, at the field.
6. **Given** a form refused for one box, **When** it is drawn again, **Then** every other box still holds what the person chose.

---

### Edge Cases

- A box's vocabulary is accepted by the form field but holds no concepts the model field accepts: the box offers nothing, and the check in FR-012 warns.
- The same concept is chosen in two boxes, which can happen only if a vocabulary is listed twice: it is saved once. Listing a vocabulary twice is refused when the field is built.
- The field is disabled: it is drawn from the record's value and saving keeps that value.
- The record's model field is a single-concept field: out of scope. The field fills a multi-concept field, or returns a list on a plain form.
- A vocabulary has no name in any language: the box is labelled with the vocabulary's URI.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The package MUST provide a form field, `ConceptsByVocabularyField`, that a developer declares on a form with a list of vocabularies, named by URI or by the package's vocabulary reference, and draws one search box per vocabulary in that order.
- **FR-002**: Each box MUST search only its own vocabulary. Where the field sits on a model form, a box MUST also offer only what the model field accepts.
- **FR-003**: On a model form, the field MUST find the model field of the same name, sort that field's concepts into their boxes when drawn, and save every box's choices to it, each concept once.
- **FR-004**: A developer MUST be able to pass a form field per vocabulary, keyed by vocabulary. A single-concept field makes its box take one concept, a multi-concept field several. A vocabulary not passed gets an optional multi-concept field.
- **FR-005**: A box's label MUST be its declared field's label, else its vocabulary's name in the active language, else the vocabulary's URI.
- **FR-006**: A box's help text MUST be its declared field's help text. When that is left at Django's default, the box MUST show the vocabulary's `skos:definition`, else its `dcterms:description`, in the active language where there is one. A help text of `False` or `None` MUST show none.
- **FR-007**: A required declared field MUST make its box required. The whole field MUST be required when any box is, unless the developer says otherwise.
- **FR-008**: A required box left empty while another box holds a value MUST refuse the form with the message "Choose a concept in <box label>.", unless the declared field has its own message for an incomplete value.
- **FR-009**: Each box MUST draw its own errors with itself, mark itself invalid and link itself to them for assistive technology. They MUST NOT appear in the field's own error list, and MUST appear in the form's errors. No box MUST carry an attribute that makes the browser stop the form.
- **FR-010**: Saving MUST keep every concept the record held that no box shows: those of vocabularies the field does not list, and those after the first in a box that takes one.
- **FR-011**: The package MUST draw the boxes as plain markup with no styling of its own, from a template a project can override, and each box's search widget MUST be one a project can replace through the declared field.
- **FR-012**: `manage.py check` MUST warn about a model form whose field lists a vocabulary its model field does not accept, naming the form, the vocabulary and the model field, under a stable identifier.
- **FR-013**: Building the field MUST be refused when it lists a vocabulary twice, declares a field for a vocabulary it does not list, or declares a field that is not a concept field. It MUST NOT read the database when it is built, so a form naming a vocabulary not yet imported still imports.
- **FR-014**: The concept search endpoint MUST accept the vocabulary a box searches, and return concepts of that vocabulary only.

### Key Entities

- **Box**: one vocabulary's part of the field, made of a form field and its search widget, with a label, help text and its own errors.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A developer adds a per-vocabulary field to an existing model form by declaring one form field, with no change to the model and no migration.
- **SC-002**: Saving a form drawn from a record and submitted unchanged leaves the record's field holding exactly what it held.
- **SC-003**: Every error about one box is drawn with that box and nowhere else on the page.
- **SC-004**: The how-to guide's example, copied into a project, draws and saves as the guide says.

## Assumptions

- The model field the form field fills is the package's multi-concept field.
- The boxes are the package's existing concept search widgets, which run in the browser.
