# QuickBooks Plugin for Claude

Skills that turn your QuickBooks Online data into plain-language business insights.

> **The QuickBooks connector is bundled with this plugin** (see [`.mcp.json`](./.mcp.json)). Sign in
> with your Intuit account when prompted. See [SETUP.md](./SETUP.md) for step-by-step
> instructions, including Claude Code.

## Skills

| Skill | What it does |
| --- | --- |
| `business-health-check` | A CFO-style briefing across Profit & Loss, Cash Flow, Balance Sheet, A/R Aging, and Sales reports: what's going well, what needs attention, and what changed. Read-only. |
| `industry-benchmark` | Compare your business — or any metric you provide — against regional and national industry peers by industry and location. Read-only. |
| `analyze-payroll-cost` | Explain why payroll spend changed, who was paid the most, and what's driving cost, with practical cost-control ideas. Read-only. |
| `chase-overdue-invoices` | Send tone-matched payment reminders for overdue invoices, with confirmation before sending. |
| `email-to-estimate-invoice` | Turn a customer email thread into a ready-to-send QuickBooks estimate or invoice. |
| `lending` | Explain QuickBooks Capital financing options (Term Loan, Line of Credit, Business Credit Card, Loan Marketplace) and help compare or shop them. |
| `payroll-employee-onboarding` | Onboard a new hire into QuickBooks Payroll from provided details or source files, with confirmation before write actions. |
| `payroll-help` | Answer read-only lookup and setup questions about your QuickBooks Payroll: employees, payroll runs, payslips, pay types, deductions, and time off. |
| `set-base-pay` | View or change an employee's base pay, pay frequency, or hours in QuickBooks Payroll, with confirmation before writing. |
| `setup` | Guides you through connecting QuickBooks and troubleshooting the connection. |

Try prompts like:

- "How is my business doing this quarter?"
- "What should I be worried about in my financials?"
- "How does my profit compare to other restaurants in Texas?"
- "Send a reminder for invoice 1042"
- "Why did payroll cost go up this month?"

## Connecting QuickBooks

The QuickBooks connector is bundled with this plugin: installing the plugin adds the `quickbooks`
MCP server declared in [`.mcp.json`](./.mcp.json) (`https://ai-inc.quickbooks.intuit.com/v1/mcp`).
Authorize it with your Intuit account and choose the QuickBooks company to use. In Claude Code,
run `/mcp`, select the **claude.ai Intuit QuickBooks** connector, and connect.

## What the bundled QuickBooks connector can do

Once you authorize it, the connector gives Claude tools that read and change data in the
QuickBooks Online company you choose. In plain words, it can:

- **Read:** company details; invoices, estimates, recurring invoices, payment links, customers,
  products and services, vendor bills, bills waiting for review, and bill payments; reports
  (profit and loss, balance sheet, cash flow, A/R and A/P aging, sales by customer and by
  product); industry and peer benchmarks; QuickBooks Capital loans, offers, and approval
  factors; payroll employees, pay rates, deductions, time off, payslips, pay schedules, and
  payroll tax setup and filing status; and CRM leads, notes, opportunities, and tasks.
- **Send:** invoices, estimates, overdue-invoice payment reminders, and payment links, by email
  to your customers.
- **Create and change:** invoices (including several at once), estimates, recurring invoices
  (including pause, resume, and skip), customers, products and services, vendor bills, CRM
  records, sales settings (payment methods, payment terms, late fees, classes, locations),
  company profile details, imported transactions, payroll employee records, employee pay rates
  and contract details, and employee work locations.
- **Delete:** invoices, estimates, and recurring invoice templates.
- **Prepare, but not complete, payments:** it can prepare a bill payment and give you a
  QuickBooks link to schedule it. It cannot pay a bill or submit payroll itself. It can also
  create payment links that customers use to pay you.
- **Start sign-up:** show an on-screen form to start a QuickBooks account or QuickBooks Money
  application, which you confirm yourself.

It has no tools to void transactions, close the books, or add or remove QuickBooks users or
change their permissions.

Claude can use any of these tools once the connector is authorized, not only through this
plugin's skills. The skills that send, delete, or change data are written to ask you to confirm
first, and the read-only skills are instructed not to write.

## Notes

- Some skills only read your QuickBooks data; others can send reminders, create draft estimates
  or invoices, or make payroll changes — those skills always confirm with you before writing
  anything.
- Output is an operational read of your QuickBooks data — not tax, legal, investment, or lending
  advice.

