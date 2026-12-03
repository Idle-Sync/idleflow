# <Project name> — threat model

The security reviewer's baseline. A change that crosses a trust boundary not listed here is a finding until this file covers it.

## Assets

<Each thing worth protecting: what it is, where it lives, and what losing its confidentiality, integrity or availability costs.>

## Actors

<Each actor that reaches the system, trusted or not: who they are, what they can reach, and what they want.>

## Trust boundaries

<Each place data or control crosses from one trust level to another: the two sides and the interface between them.>

## Threats and controls

### <trust boundary>

- <threat>: <the control that stops it, and where it is enforced>, or `open: <why it is accepted>`

## Out of scope

<Each threat or actor this model does not cover, and why.>
