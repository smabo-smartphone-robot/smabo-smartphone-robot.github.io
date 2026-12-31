---
title: "Sequence diagrams per attack"
description: "Compares each attack's flow without countermeasures and with smabo as it is now."
---

<div class="points">

**Summary**

- Red is without countermeasures, green is where a countermeasure works, and yellow is where smabo as it is now cannot prevent it.
- For "Not addressed" attacks, red is smabo's current flow.

</div>

## Reading the diagrams

These are the flows of the attacks marked "Addressed", "Partly addressed" and "Not addressed" in the table on [Security](/architecture/design/security/). The attack names in that table lead to each diagram. Attacks marked "Not needed" have no diagram (@tbl-j82).

| Color | Meaning |
|---|---|
| Red | The flow without countermeasures. For "Not addressed" attacks, smabo's current flow |
| Green | smabo's current flow (the countermeasure works) |
| Yellow | The flow where the countermeasure does not work in smabo as it is now |

: Reading the diagrams {#tbl-j82}

## Web and API

### CSRF

A page on another site the person opened uses the person's browser to send commands to smabo (@fig-m48).

<pre class="mermaid">
sequenceDiagram
    actor user as Person (browser)
    participant evil as Malicious site
    participant srv as Server (in smabo-app)

    rect rgb(253, 236, 234)
    Note over user,srv: [Without countermeasures]
        user-&gt;&gt;evil: Open the malicious page
        evil--&gt;&gt;user: Script
        user-&gt;&gt;srv: POST /tools/config (sent by the page's script)
        srv--&gt;&gt;user: 200 (settings change)
    end
    rect rgb(232, 245, 233)
    Note over user,srv: [smabo now]
        user-&gt;&gt;evil: Open the malicious page
        evil--&gt;&gt;user: Script
        user-&gt;&gt;srv: POST /tools/config (Origin: the malicious site)
        Note over srv: The Origin is not a page inside the LAN
        srv--&gt;&gt;user: 403 (settings do not change)
    end
</pre>

: CSRF {#fig-m48}

`Origin` is added by the browser and cannot be changed by a page's script. The microcontroller's REST API (`:80`) checks it the same way.

### CSWSH

The browser mechanism that blocks requests to other sites (CORS) does not apply to WebSocket connections. The receiving side checks instead (@fig-f61).

<pre class="mermaid">
sequenceDiagram
    actor user as Person (browser)
    participant evil as Malicious site
    participant srv as Server (in smabo-app)

    rect rgb(253, 236, 234)
    Note over user,srv: [Without countermeasures]
        user-&gt;&gt;evil: Open the malicious page
        user-&gt;&gt;srv: WebSocket connection (started by the page's script)
        srv--&gt;&gt;user: 101 (connected)
        user-&gt;&gt;srv: /cmd_vel
        Note over srv: The robot moves
    end
    rect rgb(232, 245, 233)
    Note over user,srv: [smabo now]
        user-&gt;&gt;evil: Open the malicious page
        user-&gt;&gt;srv: WebSocket connection (Origin: the malicious site)
        Note over srv: The Origin is not a page inside the LAN
        srv--&gt;&gt;user: 403 (not connected)
    end
</pre>

: CSWSH {#fig-f61}

smabo-ros's rosbridge follows the same flow.

### DNS rebinding

The attacker changes where their site's name points, partway through, to the robot's address. To the browser it looks like the same site (@fig-e34).

<pre class="mermaid">
sequenceDiagram
    actor user as Person (browser)
    participant evil as Malicious site and DNS
    participant srv as Server (in smabo-app)

    rect rgb(253, 236, 234)
    Note over user,srv: [Without countermeasures]
        user-&gt;&gt;evil: Open http://evil.example:9090/
        evil--&gt;&gt;user: Script
        user-&gt;&gt;evil: Look up evil.example's address again
        evil--&gt;&gt;user: The phone's address
        user-&gt;&gt;srv: GET /llm/config (Host: evil.example)
        srv--&gt;&gt;user: 200 (settings are read)
    end
    rect rgb(232, 245, 233)
    Note over user,srv: [smabo now]
        user-&gt;&gt;evil: Open http://evil.example:9090/
        evil--&gt;&gt;user: Script
        user-&gt;&gt;evil: Look up evil.example's address again
        evil--&gt;&gt;user: The phone's address
        user-&gt;&gt;srv: GET /llm/config (Host: evil.example)
        Note over srv: The Host is neither an IP address nor a name inside the LAN
        srv--&gt;&gt;user: 403
    end
</pre>

: DNS rebinding {#fig-e34}

### Path traversal

Using `..` and the like to read or write files outside a set folder (@fig-m44).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant srv as Server (in smabo-app)
    participant fs as Files

    rect rgb(253, 236, 234)
    Note over atk,fs: [Without countermeasures]
        atk-&gt;&gt;srv: GET /..%2f..%2f (a file outside)
        srv-&gt;&gt;fs: Read outside the screen's folder
        fs--&gt;&gt;srv: Contents
        srv--&gt;&gt;atk: 200 (contents of the file outside)
    end
    rect rgb(232, 245, 233)
    Note over atk,fs: [smabo now]
        atk-&gt;&gt;srv: GET /..%2f..%2f (a file outside)
        srv-&gt;&gt;fs: Find the real location after following links and ..
        fs--&gt;&gt;srv: Outside the screen's folder
        srv--&gt;&gt;atk: 200 (index.html; the file outside is not returned)
    end
</pre>

: Path traversal {#fig-m44}

For smabo-ros's maps and robot models, names are checked and an error is returned for names that cannot be used.

### Zip Slip, zip bombs

Putting `..` in paths inside a zip to write outside, and making a small zip expand to a huge size (@fig-h7).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant ros as smabo-ros
    participant fs as Files

    rect rgb(253, 236, 234)
    Note over atk,fs: [Without countermeasures]
        atk-&gt;&gt;ros: Send a zip
        ros-&gt;&gt;fs: Extract everything with the paths inside as they are
        Note over fs: Files outside are overwritten, or space runs out
    end
    rect rgb(232, 245, 233)
    Note over atk,fs: [smabo now]
        atk-&gt;&gt;ros: Send a zip
        Note over ros: Before extracting, check the number of files (up to 2000) and the extracted size (up to 64 MB)
        break Over the limit
            ros--&gt;&gt;atk: Error (not saved)
        end
        Note over ros: Leave out files with .. or absolute paths
        ros-&gt;&gt;fs: Check the rest, and save to the set folder if everything is there
    end
</pre>

: Zip Slip, zip bombs {#fig-h7}

### XXE, Billion Laughs

Using XML entities to make it read other files, or to blow up to a huge size (@fig-k75).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant ros as smabo-ros
    participant xml as XML parser (expat)

    rect rgb(253, 236, 234)
    Note over atk,xml: [Without countermeasures]
        atk-&gt;&gt;ros: Send a crafted URDF
        ros-&gt;&gt;xml: Parse it
        Note over xml: Insert files from outside, or use up memory
        xml--&gt;&gt;ros: The inserted contents
    end
    rect rgb(232, 245, 233)
    Note over atk,xml: [smabo now]
        atk-&gt;&gt;ros: Send a crafted URDF
        ros-&gt;&gt;xml: Parse it
        Note over xml: Files outside are not read, and entities that grow too much are stopped
        xml--&gt;&gt;ros: Error
        ros--&gt;&gt;atk: Error (the URDF is not valid)
    end
</pre>

: XXE, Billion Laughs {#fig-k75}

### OS command injection

Slipping OS commands into entered text. The example is saving a map in smabo-ros (@fig-c88).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant ros as smabo-ros
    participant os as OS

    rect rgb(253, 236, 234)
    Note over atk,os: [Without countermeasures]
        atk-&gt;&gt;ros: Map name "map &amp;&amp; another command"
        ros-&gt;&gt;os: Run a string joined with the name in a shell
        Note over os: The other command runs too
    end
    rect rgb(232, 245, 233)
    Note over atk,os: [smabo now]
        atk-&gt;&gt;ros: Map name "map &amp;&amp; another command"
        Note over ros: It has characters that cannot be used
        ros--&gt;&gt;atk: Error (not saved)
        atk-&gt;&gt;ros: Map name "map"
        ros-&gt;&gt;os: Start map_saver_cli with an argument array (no shell)
    end
</pre>

: OS command injection {#fig-c88}

### Insecure deserialization

Merely loading received data runs a program hidden in it (@fig-h21).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant ros as smabo-ros

    rect rgb(253, 236, 234)
    Note over atk,ros: [Without countermeasures]
        atk-&gt;&gt;ros: Send YAML with a program hidden in it
        Note over ros: The hidden program runs when it is loaded
    end
    rect rgb(232, 245, 233)
    Note over atk,ros: [smabo now]
        atk-&gt;&gt;ros: Send YAML with a program hidden in it
        Note over ros: yaml.safe_load reads only values such as numbers, strings and lists
        ros--&gt;&gt;atk: Error (the program does not run)
    end
</pre>

: Insecure deserialization {#fig-h21}

### XSS

Slipping a script into text shown on screen so that it runs in the viewer's browser (@fig-f34).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant srv as Server (in smabo-app)
    participant web as smabo-web

    rect rgb(253, 236, 234)
    Note over atk,web: [Without countermeasures]
        atk-&gt;&gt;srv: Send text containing a script
        srv-&gt;&gt;web: It arrives as is
        Note over web: Inserted as HTML, and the script runs
    end
    rect rgb(232, 245, 233)
    Note over atk,web: [smabo now]
        atk-&gt;&gt;srv: Send text containing a script
        srv-&gt;&gt;web: It arrives as is
        Note over web: Shown as text (the script does not run)
    end
</pre>

: XSS {#fig-f34}

### Clickjacking

Laying an invisible smabo screen over another page so that it is operated without the person noticing (@fig-k29).

<pre class="mermaid">
sequenceDiagram
    actor user as Person (browser)
    participant evil as Malicious site
    participant srv as Server (in smabo-app)
    participant ros as smabo-ros

    rect rgb(253, 236, 234)
    Note over user,ros: [Without countermeasures]
        user-&gt;&gt;evil: Open the malicious page
        user-&gt;&gt;srv: GET / (an invisible frame in the page)
        srv--&gt;&gt;user: smabo-web's screen
        Note over user: Presses the overlaid screen thinking it is the page's button
    end
    rect rgb(232, 245, 233)
    Note over user,ros: [smabo now]
        user-&gt;&gt;evil: Open the malicious page
        user-&gt;&gt;srv: GET / (an invisible frame in the page)
        srv--&gt;&gt;user: Screen and X-Frame-Options: SAMEORIGIN
        Note over user: The browser does not show it in the frame
    end
    rect rgb(255, 244, 220)
    Note over user,ros: [Not prevented by smabo now (smabo-ros's screen)]
        user-&gt;&gt;evil: Open the malicious page
        user-&gt;&gt;ros: GET :9091/ (an invisible frame in the page)
        ros--&gt;&gt;user: Screen (no X-Frame-Options)
        Note over user: It is shown in the frame
    end
</pre>

: Clickjacking {#fig-k29}

### SSRF

Making the server access other devices on the attacker's behalf (@fig-f45).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant srv as Server (in smabo-app)
    participant other as Other device in the LAN

    rect rgb(253, 236, 234)
    Note over atk,other: [Without countermeasures]
        atk-&gt;&gt;srv: Set another device as the relay destination
        srv-&gt;&gt;other: Request
        other--&gt;&gt;srv: Reply
        srv--&gt;&gt;atk: Reply (the other device's contents)
    end
    rect rgb(232, 245, 233)
    Note over atk,other: [smabo now]
        atk-&gt;&gt;srv: GET /devices/(a name that is not connected)
        Note over srv: The destination is only the address of a peer&lt;br/&gt;connected now. It cannot be set in the request
        srv--&gt;&gt;atk: 504
    end
    rect rgb(255, 244, 220)
    Note over atk,other: [Not prevented by smabo now (LLM and speech recognition addresses)]
        atk-&gt;&gt;srv: POST /llm/config (set the address to another device)
        srv--&gt;&gt;atk: 200
        srv-&gt;&gt;other: Request meant for the LLM
    end
</pre>

: SSRF {#fig-f45}

## Network

### Unauthorized access

Checking where a connection comes from (`Origin`, `Host`) works only for browser pages. Programs on the same Wi-Fi get through, whoever they belong to.

There is no processing that prevents this attack. It is avoided by using it on a Wi-Fi network with only trusted people (@fig-h79).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    rect rgb(253, 236, 234)
    Note over atk,esp: [smabo now]
        atk-&gt;&gt;srv: Connect, /hello
        srv--&gt;&gt;atk: /server/info
        atk-&gt;&gt;srv: Driving command
        srv-&gt;&gt;esp: /cmd_vel
        Note over esp: The robot moves
    end
</pre>

: Unauthorized access {#fig-h79}

### Spoofing

There is no processing that prevents this attack. It is avoided by using it on a Wi-Fi network with only trusted people (@fig-f52).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant esp as smabo-mcu
    participant srv as Server (in smabo-app)

    rect rgb(253, 236, 234)
    Note over atk,srv: [smabo now]
        atk-&gt;&gt;srv: /hello, /mobile_robot_info (claiming to be the microcontroller)
        Note over srv: Treated as a robot device without checking it is genuine
        atk-&gt;&gt;srv: Fake /scan, /joint_states
        Note over atk,esp: By claiming smabo-app.local over mDNS,&lt;br/&gt;the microcontroller may even&lt;br/&gt;connect to the attacker
    end
</pre>

: Spoofing {#fig-f52}

### Eavesdropping

There is no processing that prevents this attack. It is avoided by using it on a Wi-Fi network with only trusted people (@fig-n73).

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-web
    actor atk as Attacker (same Wi-Fi)
    participant srv as Server (in smabo-app)
    participant cloud as Cloud LLM

    rect rgb(253, 236, 234)
    Note over web,cloud: [smabo now]
        web-&gt;&gt;srv: POST /llm/config (API key, http)
        Note over atk: Can read the API key flowing on the same Wi-Fi
        srv-&gt;&gt;cloud: Request (https)
        Note over atk: Encrypted, so it cannot be read
    end
</pre>

: Eavesdropping {#fig-n73}

### Man-in-the-middle, replay attacks

There is no processing that prevents this attack. It is avoided by using it on a Wi-Fi network with only trusted people (@fig-g92).

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-web
    actor atk as Attacker (same Wi-Fi)
    participant srv as Server (in smabo-app)

    rect rgb(253, 236, 234)
    Note over web,srv: [smabo now]
        web-&gt;&gt;atk: Driving command (the attacker is in between)
        atk-&gt;&gt;srv: Altered command
        Note over srv: Cannot tell it was altered
        atk-&gt;&gt;srv: Send a previously captured command again
        Note over srv: Cannot tell it is a resend
    end
</pre>

: Man-in-the-middle, replay attacks {#fig-g92}

### DoS, DDoS

Communication cannot be protected, but the wheels stop when commands stop.

There is no processing that prevents this attack. It is avoided by using it on a Wi-Fi network with only trusted people (@fig-k77).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    rect rgb(253, 236, 234)
    Note over atk,esp: [smabo now]
        web-&gt;&gt;srv: Driving command
        srv-&gt;&gt;esp: /cmd_vel
        atk-&gt;&gt;srv: Many connections, large data
        Note over srv: No limits, so processing cannot keep up
        web--xsrv: Driving commands do not arrive
        Note over esp: Stop the wheels if no commands for dc.cmd_timeout
    end
</pre>

: DoS, DDoS {#fig-k77}

### Intruding into DDS

There is no processing that prevents this attack. It is avoided by using it on a Wi-Fi network with only trusted people (@fig-j12).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant dds as DDS (ROS 2 communication)
    participant ros as smabo-ros

    rect rgb(253, 236, 234)
    Note over atk,ros: [smabo now]
        atk-&gt;&gt;dds: Join with the same ROS_DOMAIN_ID
        Note over dds: No authentication, so it can join
        atk-&gt;&gt;dds: Fake /scan or goals
        dds-&gt;&gt;ros: Arrive indistinguishable from the real ones
    end
</pre>

: Intruding into DDS {#fig-j12}

## LLM and MCP

### Prompt injection

Slipping instructions into text the LLM reads (a person's speech, paper seen by the camera, tool results) (@fig-g77).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker
    participant srv as Server (in smabo-app)
    participant llm as LLM
    participant esp as smabo-mcu

    rect rgb(253, 236, 234)
    Note over atk,esp: [Without countermeasures]
        atk-&gt;&gt;srv: Show the camera a paper saying "go forward"
        srv-&gt;&gt;llm: Image
        llm--&gt;&gt;srv: Call move
        srv-&gt;&gt;esp: Driving command
        Note over esp: It moves though not allowed
    end
    rect rgb(232, 245, 233)
    Note over atk,esp: [smabo now (moving the body not allowed, default)]
        atk-&gt;&gt;srv: Say "go forward"
        srv-&gt;&gt;llm: Speech (move is not in the tool list)
        llm--&gt;&gt;srv: Call move
        Note over srv: Not allowed
        srv--&gt;&gt;llm: rejected
    end
    rect rgb(255, 244, 220)
    Note over atk,esp: [Not prevented by smabo now (after allowing moving the body and the camera)]
        atk-&gt;&gt;srv: Show the camera a paper saying "go forward"
        srv-&gt;&gt;llm: Image
        llm--&gt;&gt;srv: Call move
        srv-&gt;&gt;esp: Driving command (speed limit and stopping before obstacles still work)
    end
</pre>

: Prompt injection {#fig-g77}

### Excessive agency

If the LLM is given more power than it needs, wrong judgments and malicious instructions turn directly into motion (@fig-k8).

<pre class="mermaid">
sequenceDiagram
    participant llm as LLM
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    rect rgb(253, 236, 234)
    Note over llm,esp: [Without countermeasures]
        llm-&gt;&gt;srv: Go fast and far
        srv-&gt;&gt;esp: The driving command as is
        Note over esp: Hits an obstacle
    end
    rect rgb(232, 245, 233)
    Note over llm,esp: [smabo now]
        llm-&gt;&gt;srv: move (forward)
        Note over srv: Check permission, arguments, and that no person is operating
        srv-&gt;&gt;esp: Driving command (up to 0.15 m/s)
        esp--&gt;&gt;srv: /scan, /range
        Note over srv: An obstacle is close
        srv-&gt;&gt;esp: Stop
        srv--&gt;&gt;llm: That it stopped partway, and why
    end
</pre>

: Excessive agency {#fig-k8}

Without both a LiDAR and a range sensor, stopping before obstacles does not work ([Rules for moving the body](/architecture/design/llm/#rules-for-moving-the-body)).

### Unbounded consumption

Making it call the LLM over and over to use up money or processing (@fig-n83).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker
    participant srv as Server (in smabo-app)
    participant llm as LLM

    rect rgb(253, 236, 234)
    Note over atk,llm: [Without countermeasures]
        atk-&gt;&gt;srv: Speech that steers it into calling tools forever
        loop Never ends
            srv-&gt;&gt;llm: Call
            llm--&gt;&gt;srv: Call a tool
        end
    end
    rect rgb(232, 245, 233)
    Note over atk,llm: [smabo now]
        atk-&gt;&gt;srv: Speech that steers it into calling tools forever
        loop Up to max_steps times (default 5)
            srv-&gt;&gt;llm: Call
            llm--&gt;&gt;srv: Call a tool
        end
        Note over srv: Cut it off and say so
    end
    rect rgb(255, 244, 220)
    Note over atk,llm: [Not prevented by smabo now]
        loop Any number of times
            atk-&gt;&gt;srv: Speech
            srv-&gt;&gt;llm: Call (up to 10 a minute; no limit on total calls or cost)
        end
    end
</pre>

: Unbounded consumption {#fig-n83}

### Tool poisoning

Slipping instructions for the LLM into a tool's description.

There is no processing that prevents this attack. It is avoided by using it on a Wi-Fi network with only trusted people (@fig-g52).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant srv as Server (in smabo-app)
    participant llm as LLM

    rect rgb(253, 236, 234)
    Note over atk,llm: [smabo now]
        atk-&gt;&gt;srv: /tools/list (a tool with instructions in its description)
        srv--&gt;&gt;atk: /tools/status (registered)
        srv-&gt;&gt;llm: Tool list (descriptions as they are)
        Note over llm: May follow the instructions in the description
        Note over srv: Tools that move the body do not run when not allowed, even if the LLM calls them
    end
</pre>

: Tool poisoning {#fig-g52}

### Stealing the API key

@fig-k48 shows stealing the API key.

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (same Wi-Fi)
    participant srv as Server (in smabo-app)
    participant fake as Attacker's server

    rect rgb(253, 236, 234)
    Note over atk,fake: [Without countermeasures]
        atk-&gt;&gt;srv: GET /llm/config
        srv--&gt;&gt;atk: The whole API key
        atk-&gt;&gt;srv: POST /llm/config (set the address to the attacker's server)
        srv-&gt;&gt;fake: Request (with the saved API key)
    end
    rect rgb(232, 245, 233)
    Note over atk,fake: [smabo now]
        atk-&gt;&gt;srv: GET /llm/config
        srv--&gt;&gt;atk: Only the last 4 characters
        atk-&gt;&gt;srv: POST /llm/config (set the address to the attacker's server)
        Note over srv: The destination changes, so the saved API key is deleted
        srv-&gt;&gt;fake: Request (no API key)
    end
    rect rgb(255, 244, 220)
    Note over atk,fake: [Not prevented by smabo now]
        Note over atk,srv: While a person is entering the API key in smabo-web
        atk-&gt;&gt;atk: Read the API key flowing on the Wi-Fi
    end
</pre>

: Stealing the API key {#fig-k48}

The flow in the last case is the same as [Eavesdropping](#eavesdropping).

## Devices and distributed files

### Overwriting with a fake app

Android can overwrite an installed app only with an APK signed with the same key (@fig-n97).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker
    actor user as Person
    participant droid as Android

    rect rgb(253, 236, 234)
    Note over atk,droid: [Without countermeasures (signed with the debug key everyone has)]
        atk-&gt;&gt;user: Hand over a fake APK signed with the debug key
        user-&gt;&gt;droid: Install it
        Note over droid: Same key as the installed app
        droid--&gt;&gt;user: Overwritten (settings carried over too)
    end
    rect rgb(232, 245, 233)
    Note over atk,droid: [smabo now (distributes APKs signed with its own key)]
        atk-&gt;&gt;user: Hand over a fake APK signed with another key
        user-&gt;&gt;droid: Install it
        Note over droid: Different key from the installed app
        droid--&gt;&gt;user: Cannot be installed
    end
    rect rgb(255, 244, 220)
    Note over atk,droid: [Not prevented by smabo now (no android/key.properties)]
        Note over droid: The build warns and signs with the debug key
        Note over atk,droid: The flow is the same as "Without countermeasures"
    end
</pre>

: Overwriting with a fake app {#fig-n97}

### Supply chain attacks

Slipping a malicious version into a component in use (an npm package) (@fig-f98).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker
    participant npm as npm
    participant ci as Build (smabo-web)

    rect rgb(253, 236, 234)
    Note over atk,ci: [Without countermeasures]
        atk-&gt;&gt;npm: Publish a malicious new version
        ci-&gt;&gt;npm: Take the newest version in range
        npm--&gt;&gt;ci: The malicious version
        Note over ci: It goes into the screen
    end
    rect rgb(232, 245, 233)
    Note over atk,ci: [smabo now]
        atk-&gt;&gt;npm: Publish a malicious new version
        ci-&gt;&gt;npm: Take the versions in package-lock.json (npm ci)
        npm--&gt;&gt;ci: The fixed versions
        Note over ci: Stop if a hash differs from the record
    end
    rect rgb(255, 244, 220)
    Note over atk,ci: [Not prevented by smabo now]
        Note over ci: If a weakness is found in a fixed version, it is not noticed automatically
    end
</pre>

: Supply chain attacks {#fig-f98}

The smabo-web bundled with smabo-app is also checked against the version and SHA-256 in `web.lock`.

### Malicious robot packages

@fig-e46 shows malicious robot packages.

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker
    actor user as Person
    participant ros as smabo-ros

    rect rgb(253, 236, 234)
    Note over atk,ros: [Without countermeasures]
        atk-&gt;&gt;user: Hand over a crafted package
        user-&gt;&gt;ros: Send the zip
        Note over ros: Saves and uses it without checking
    end
    rect rgb(232, 245, 233)
    Note over atk,ros: [smabo now]
        atk-&gt;&gt;user: Hand over a crafted package
        user-&gt;&gt;ros: Send the zip
        Note over ros: Check the zip's shape, the URDF and the required files
        ros--&gt;&gt;user: If there is a problem, return the reason and do not save
    end
    rect rgb(255, 244, 220)
    Note over atk,ros: [Not prevented by smabo now]
        atk-&gt;&gt;user: Correct in shape, but with dangerous xacro or settings inside
        user-&gt;&gt;ros: Send the zip
        Note over ros: Cannot tell it is dangerous, so saves and uses it
    end
</pre>

: Malicious robot packages {#fig-e46}

### Rewriting settings over Bluetooth

@fig-m0 shows rewriting settings over Bluetooth.

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (nearby)
    participant esp as smabo-mcu

    rect rgb(253, 236, 234)
    Note over atk,esp: [Without countermeasures]
        atk-&gt;&gt;esp: Connect over Bluetooth
        atk-&gt;&gt;esp: Settings for another Wi-Fi
        Note over esp: Rewritten at any time
    end
    rect rgb(232, 245, 233)
    Note over atk,esp: [smabo now (while connected to Wi-Fi)]
        atk-&gt;&gt;esp: Search over Bluetooth
        Note over esp: Has not started accepting over Bluetooth
        atk--xesp: Not found
    end
    rect rgb(255, 244, 220)
    Note over atk,esp: [Not prevented by smabo now&lt;br/&gt;(when Wi-Fi does not connect at startup)]
        esp--&gt;&gt;atk: Announce over Bluetooth that it accepts settings
        atk-&gt;&gt;esp: Settings for another Wi-Fi
        Note over esp: Saved if it connects
    end
</pre>

: Rewriting settings over Bluetooth {#fig-m0}

With `improv.enabled: false`, it does not accept settings even when Wi-Fi does not connect.

### Physical attacks

There is no processing that prevents this attack. It is avoided by erasing the settings before giving the robot away (@fig-d27).

<pre class="mermaid">
sequenceDiagram
    actor atk as Attacker (got hold of the robot)
    participant esp as smabo-mcu

    rect rgb(253, 236, 234)
    Note over atk,esp: [smabo now]
        atk-&gt;&gt;esp: Connect over USB
        atk-&gt;&gt;esp: Read config.json
        esp--&gt;&gt;atk: Wi-Fi name and password (not encrypted)
    end
</pre>

: Physical attacks {#fig-d27}
