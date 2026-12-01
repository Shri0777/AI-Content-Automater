import Link from "next/link";

import { DitherField } from "@/components/DitherField";
import { Icon, type IconName } from "@/components/Icon";
import { Logo, Reveal } from "@/components/Motion";
import { PressPreview } from "@/components/PressPreview";
import { SiteHeader } from "@/components/SiteHeader";

const STEPS: { title: string; text: string; icon: IconName }[] = [
  {
    title: "Finds the news",
    text: "Reads the feeds for your topics, drops stale and repeated stories, and lets your AI pick the most credible one.",
    icon: "news",
  },
  {
    title: "Writes the post",
    text: "Your text model writes the caption in your words and credits the source.",
    icon: "pen",
  },
  {
    title: "Makes the poster",
    text: "Your image model paints the artwork; the headline is drawn on it, so it is always spelled right.",
    icon: "image",
  },
  {
    title: "Checks it",
    text: "An AI review scores it, fixed rules decide the verdict, and weak posts are corrected up to twice.",
    icon: "review",
  },
  {
    title: "Posts on time",
    text: "At the times you set, after your approval, or on its own when the review is spotless.",
    icon: "send",
  },
];

const PROMISES: { title: string; text: string; icon: IconName }[] = [
  {
    title: "Your own AI keys",
    text: "Claude, OpenAI, OpenRouter, Groq, Ollama, fal or NVIDIA. Keys are encrypted and never shown again.",
    icon: "key",
  },
  {
    title: "Never posts twice",
    text: "If a platform takes a post but never answers, it asks you instead of risking a duplicate.",
    icon: "shield",
  },
  {
    title: "Nothing stale, no filler",
    text: "If no article is good enough, nothing is posted. After downtime, late posts are skipped, not sent.",
    icon: "clock",
  },
];

function delay(ms: number) {
  return { "--delay": `${ms}ms` } as React.CSSProperties;
}

export default function LandingPage() {
  return (
    <main>
      <SiteHeader />

      <section className="surface-dark relative isolate overflow-hidden bg-ink text-paper">
        <div className="absolute inset-0 -z-10 opacity-90 lg:left-1/3">
          <DitherField />
        </div>
        <div className="absolute inset-0 -z-10 bg-gradient-to-r from-ink via-ink/85 to-ink/20" />
        <div className="grid items-center gap-14 px-4 pt-32 pb-24 sm:px-8 sm:pt-40 sm:pb-32 lg:grid-cols-[minmax(0,1.15fr)_minmax(0,0.85fr)] lg:gap-10">
          <div>
            <h1 className="max-w-4xl text-[clamp(3rem,7.2vw,6rem)] leading-[0.9] tracking-[-0.055em]">
              <span className="rise block" style={delay(80)}>
                News in.
              </span>
              <span className="rise block" style={delay(220)}>
                Posters out.
              </span>
              <span className="rise block" style={delay(360)}>
                On your schedule.
              </span>
            </h1>
            <p className="rise mt-10 max-w-xl text-lg text-paper/85" style={delay(520)}>
              It finds the news on topics you choose, makes a poster with your own AI models, checks
              it, and posts it to your accounts when you say so.
            </p>
            <div className="rise mt-10 flex flex-wrap gap-3" style={delay(640)}>
              <Link
                href="/register"
                className="group inline-flex items-center gap-2 bg-signal px-6 py-3.5 text-paper transition-[background-color,color,box-shadow] duration-200 hover:bg-paper hover:text-ink hover:shadow-float"
              >
                Create an account
                <Icon name="arrowRight" className="lean size-[1.15rem]" />
              </Link>
              <Link href="/login" className="border border-paper/50 px-6 py-3.5 transition-colors hover:border-paper hover:bg-paper/10">
                Sign in
              </Link>
            </div>
          </div>
          <div className="rise mx-auto w-full max-w-sm lg:mr-0 lg:max-w-[25rem]" style={delay(760)}>
            <PressPreview />
          </div>
        </div>
      </section>

      <section aria-labelledby="how" className="px-4 py-24 sm:px-8 sm:py-32">
        <div className="flex flex-col gap-4 border-t border-ink/25 pt-4 sm:flex-row sm:items-baseline sm:justify-between">
          <h2 id="how" className="text-lg text-ink">
            How a post is made
          </h2>
          <p className="max-w-md text-body/90">Five stages, each one logged, so you can always see how a post was made.</p>
        </div>
        <Reveal className="relative mt-14">
          <span aria-hidden="true" className="absolute top-6 right-0 left-6 hidden h-px bg-ink/15 lg:block" />
          <span aria-hidden="true" className="line-track absolute top-6 right-0 left-6 hidden h-px bg-signal lg:block" />
          <span aria-hidden="true" className="absolute top-6 bottom-6 left-6 w-px bg-ink/15 lg:hidden" />
          <ol className="grid gap-10 lg:grid-cols-5 lg:gap-6">
            {STEPS.map((step, index) => (
              <li key={step.title} className="group relative flex gap-5 lg:flex-col lg:gap-0">
                <span
                  className="line-stop relative z-10 flex size-12 shrink-0 items-center justify-center border border-ink/20 bg-paper text-ink transition-colors duration-300 group-hover:border-signal group-hover:bg-signal group-hover:text-paper"
                  style={{ "--i": index } as React.CSSProperties}
                >
                  <Icon name={step.icon} className="size-5" />
                </span>
                <div className="lg:pt-8">
                  <span className="text-sm text-body tabular-nums">Stage {index + 1}</span>
                  <h3 className="mt-1 text-title text-ink">{step.title}</h3>
                  <p className="mt-3 max-w-xs">{step.text}</p>
                </div>
              </li>
            ))}
          </ol>
        </Reveal>
      </section>

      <section aria-labelledby="promises" className="bg-mist px-4 py-24 sm:px-8 sm:py-32">
        <Reveal>
          <h2 id="promises" className="max-w-3xl text-headline text-ink">
            Built to be trusted with your accounts.
          </h2>
        </Reveal>
        <div className="mt-14 grid gap-10 md:grid-cols-3 md:gap-0">
          {PROMISES.map((promise, index) => (
            <Reveal
              key={promise.title}
              delay={index * 120}
              className="md:border-l md:border-ink/25 md:px-6 md:first:border-l-0 md:first:pl-0"
            >
              <span className="flex size-11 items-center justify-center bg-paper text-signal">
                <Icon name={promise.icon} className="size-5" />
              </span>
              <h3 className="mt-6 text-title text-ink">{promise.title}</h3>
              <p className="mt-3 max-w-sm">{promise.text}</p>
            </Reveal>
          ))}
        </div>
      </section>

      {/* The mist shows through the stepped top edge of the closing band. */}
      <div className="bg-mist">
        <section className="surface-dark stair-top relative overflow-hidden bg-night px-4 pt-36 pb-24 text-paper sm:px-8 sm:pt-44">
          <div aria-hidden="true" className="absolute right-0 bottom-0 hidden w-[38%] md:block">
            <div className="ml-auto flex flex-col items-end">
              <span className="dither-still block h-16 w-1/3 opacity-60" />
              <span className="dither-still block h-16 w-2/3 opacity-75" />
              <span className="dither-still block h-16 w-full opacity-90" />
            </div>
          </div>
          <Reveal className="relative max-w-2xl">
            <h2 className="text-headline">Try it with no keys at all.</h2>
            <p className="mt-6 max-w-xl text-lg text-paper/80">
              Demo mode uses built-in stand-ins for the AI, the news and the social network, so you can
              follow a post from start to finish before adding anything of your own.
            </p>
            <Link
              href="/register"
              className="group mt-10 inline-flex items-center gap-2 bg-signal px-6 py-3.5 text-paper transition-colors duration-200 hover:bg-paper hover:text-ink"
            >
              Create an account
              <Icon name="arrowRight" className="lean size-[1.15rem]" />
            </Link>
          </Reveal>
        </section>
      </div>

      <footer className="surface-dark bg-night px-4 pb-10 text-paper sm:px-8">
        <div className="border-t border-paper/15 pt-10">
          <p className="flex items-center gap-3 text-[clamp(2rem,6vw,4.5rem)] leading-none tracking-[-0.05em] text-paper">
            <Logo onDark className="size-[0.75em]" />
            AI Content Automator
          </p>
          <p className="mt-8 text-sm text-paper/70">Demo content is canned, not real AI output.</p>
        </div>
      </footer>
    </main>
  );
}
