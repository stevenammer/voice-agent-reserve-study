# Give the small model a job it can finish

Say you’ve got a laptop and a little server. Which one should do what? I had the server compress the long attachment and the laptop answer the question. It worked beautifully on a stack of repeated logs. Then I tried it on a short note. Same number of tokens, an extra trip across the network, and a slower answer. Fair enough.

I’d start with three inputs. Pick a short note, a long repeated file, and a long file where one line changes the answer. Run each one direct and through compression. Count the tokens your actual model sees. Time the whole trip. Check what the model says happened to that one line.

On the repeated log, we went from 57 seconds to 13. On the short note, we added about 1.4 seconds. In the EFFORT test the model even repeated the denial before telling us to proceed. The denial made it through just fine. The answer was wrong.

For code, I’d start with one small change with a test I can write before I see the patch. MiniCPM fixed two of three little Python tasks here. All three models initially lost the original display spelling of a normalized label. We gave MiniCPM that specific failure and let it try once. Then we applied the patch in a fresh fixture and ran the tests again. It took longer than generating a patch and calling it done. It also gave me something I could review.

If you’re choosing a thinking partner, give it a question you’d actually want answered. Wait for the first complete useful sentence, then read the full reply. I want to know whether it can help me decide what to do after lunch. I can already generate words while I wait.

[Headroom comparison](../study9/oracle-headroom-laptop-model/README.md) · [Attachment test](../study9/effort-attachment-compression/README.md) · [Local code draft evidence](https://github.com/stevenammer/routing-model-surgery/tree/main/results/local-coder-feedback)
