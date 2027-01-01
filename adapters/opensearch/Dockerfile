FROM opensearchproject/opensearch:3.0.0

COPY --chown=opensearch:opensearch lucene/src/main/java /tmp/fidel-src
COPY --chown=opensearch:opensearch opensearch/src/main/java /tmp/fidel-src
COPY --chown=opensearch:opensearch opensearch/plugin-descriptor.properties /tmp/fidel-plugin/plugin-descriptor.properties

RUN mkdir -p /tmp/fidel-classes \
    && /usr/share/opensearch/jdk/bin/javac --release 21 -encoding UTF-8 \
        -cp '/usr/share/opensearch/lib/*' -d /tmp/fidel-classes \
        /tmp/fidel-src/org/fidelsearch/lucene/*.java \
        /tmp/fidel-src/org/fidelsearch/opensearch/*.java \
    && /usr/share/opensearch/jdk/bin/jar --create --file /tmp/fidel-plugin/fidel-search.jar \
        -C /tmp/fidel-classes . \
    && /usr/share/opensearch/jdk/bin/jar --create --no-manifest --file /tmp/fidel-search.zip \
        -C /tmp/fidel-plugin . \
    && /usr/share/opensearch/bin/opensearch-plugin install --batch file:///tmp/fidel-search.zip
