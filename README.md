# ZLib to qBittorrent - Torrent Parser

A Docker-based application that fetches and parses torrent links from Anna's Archive ZLib torrents page, filters out metadata torrents, and downloads all data torrents for easy upload to qBittorrent.

## Features

- 🔍 Automatically fetches and parses torrent links from Anna's Archive
- 🎯 Filters out metadata torrents (only downloads data torrents)
- 📦 Downloads all non-metadata torrent files
- 🤖 Generates a batch script for easy qBittorrent upload
- 📊 Creates a detailed summary of all downloaded torrents
- 🐳 Fully containerized with Docker

## Prerequisites

- Docker
- Docker Compose (optional, but recommended)

## Quick Start

### Using Docker Compose (Recommended)

```bash
# Build and run the application
docker-compose up

# The torrents will be downloaded to ./output directory
```

### Using Docker directly

```bash
# Build the image
docker build -t zlib-torrent-parser .

# Run the container
docker run -v $(pwd)/output:/output zlib-torrent-parser
```

### Running locally (without Docker)

```bash
# Install dependencies
pip install -r requirements.txt

# Run the script
python parse_torrents.py
```

## Output

After running, you'll find the following in the `output/` directory:

1. **`*.torrent`** - All downloaded torrent files (validated bencode format)
2. **`torrents_summary.txt`** - A detailed summary with download status for each torrent
3. **`torrent_urls.txt`** - A simple list of all torrent URLs for reference
4. **`add_to_qbittorrent.sh`** - A batch script to add torrents via qBittorrent API

## Adding Torrents to qBittorrent

### Method 1: Manual Upload

1. Open qBittorrent web UI
2. Click "Add Torrent File"
3. Select all `.torrent` files from the `output/` directory
4. Configure download settings and start

### Method 2: Batch Upload via API

If you have qBittorrent's Web UI enabled:

```bash
cd output
./add_to_qbittorrent.sh [host] [port]

# Examples:
./add_to_qbittorrent.sh localhost 8080
./add_to_qbittorrent.sh 192.168.1.100 8080
```

**Note:** Make sure qBittorrent's Web UI is enabled and accessible.

To enable Web UI in qBittorrent:
1. Go to Tools → Options → Web UI
2. Enable "Web User Interface (Remote control)"
3. Set port (default: 8080)
4. Set username/password if authentication is enabled

### Method 3: Using qBittorrent CLI

```bash
cd output
for torrent in *.torrent; do
    qbittorrent "$torrent"
done
```

## Configuration

You can modify the script behavior by editing `parse_torrents.py`:

- **`SOURCE_URL`** - The URL to fetch torrents from (default: Anna's Archive ZLib page)
- **`OUTPUT_DIR`** - Where to save torrent files (default: `/output`)
- **`USER_AGENT`** - User agent string for HTTP requests

## Project Structure

```
zlib2qbit/
├── parse_torrents.py      # Main Python script
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker image definition
├── docker-compose.yml    # Docker Compose configuration
├── .dockerignore         # Docker ignore patterns
├── .gitignore           # Git ignore patterns
├── README.md            # This file
└── output/              # Generated torrent files (created on run)
```

## How It Works

1. **Fetch**: Downloads the HTML page from Anna's Archive ZLib torrents
2. **Parse**: Extracts all torrent links using BeautifulSoup
3. **Filter**: Removes metadata torrents based on filename patterns
4. **Download**: Downloads each non-metadata torrent file with retry logic and validation
5. **Generate**: Creates helper scripts and summary files

### Supported Torrent Formats

The tool recognizes and downloads these Anna's Archive torrent formats:

- **Data torrents**: `pilimi-zlib-0-119999.torrent`
- **Archive data files**: `annas_archive_data__aacid__zlib3_files__20251027T180254Z.torrent`

The tool automatically filters out:
- Metadata torrents (`*metadata*.torrent`)
- JSON/text files (`.json`, `.txt`)
- Meta information files (`*_meta.torrent`, `*-meta.torrent`)

## Troubleshooting

### Container fails to fetch page

- Check your internet connection
- Verify that Anna's Archive is accessible from your network
- Some networks may block access to certain sites

### Permission errors on output directory

```bash
# Fix permissions
chmod -R 755 output/
```

### Docker build fails

```bash
# Clean Docker cache and rebuild
docker-compose down
docker system prune -f
docker-compose build --no-cache
docker-compose up
```

## Development

To modify and test the script:

1. Edit `parse_torrents.py`
2. Rebuild the Docker image: `docker-compose build`
3. Run: `docker-compose up`

## Security Note

This tool is designed for downloading public domain and legally shareable content. Please ensure you have the right to download and share any content you access through this tool.

## License

This project is provided as-is for educational and personal use.

## Contributing

Feel free to submit issues or pull requests to improve this tool.

## Acknowledgments

- Anna's Archive for providing access to public domain books
- The Python community for excellent libraries (requests, BeautifulSoup)
