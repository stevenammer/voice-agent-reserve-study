# Change the answer labels and run it again

Suppose the right move is “call back tomorrow” and the model says option B. You copy part of the model’s state from another example, and now it says B there too. Did you move the meaning of “call back tomorrow”? Give B to a different answer and see what happens.

I like this test because that second run can ruin a perfectly good headline. On the Qwen tests, a final-position patch was great at flipping the answer letter. We didn’t get the same result when we patched earlier, before the answer mapping. In a small trained scheduler, we did move an intent while keeping the recipient’s own appointment in most of the replication cases. A follow-up with held-out sentence encoders missed the safer control that edited the recipient’s state directly.

If you’re doing this yourself, change the label separately from the underlying decision. Keep one field the recipient must retain, then see whether you accidentally copied the donor’s field. Run a no-change control. Test phrasing you didn’t tune on. Save the failures next to the result.

Lean gives me another kind of check. I can write down a rule that says a stale revision can’t be promoted and prove the rule from the inputs I gave it. Then I still have to test that the app reads the current revision at the right moment. I want both receipts before I use either one to make a promise.

[Qwen position experiment](https://github.com/stevenammer/routing-model-surgery/tree/main/results/v4) · [Scheduler transfer](https://github.com/stevenammer/routing-model-surgery/tree/main/results/v5) · [Held-out encoder test](https://github.com/stevenammer/routing-model-surgery/tree/main/results/v6)
