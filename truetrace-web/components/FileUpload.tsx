'use client';

import Image from 'next/image';
import { useEffect, useRef, useState } from 'react';
import type { InvestigationPurpose } from '@/lib/types';

const purposes = [
  ['general', 'General image'],
  ['product', 'Product photo'],
  ['damage', 'Damage claim'],
  ['receipt', 'Receipt'],
] as const;

export default function FileUpload({
  onAnalyze, pending, error,
}: {
  onAnalyze: (file: File, purpose: InvestigationPurpose) => void;
  pending: boolean;
  error: string;
}) {
  const selection = useRef(0);
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState('');
  const [purpose, setPurpose] = useState<InvestigationPurpose>('general');
  const [dragging, setDragging] = useState(false);
  const [fileError, setFileError] = useState('');
  const [submitted, setSubmitted] = useState(false);
  const [reading, setReading] = useState(false);

  useEffect(() => {
    if (!file) return;
    const url = URL.createObjectURL(file);
    const update = requestAnimationFrame(() => setPreview(url));
    return () => {
      cancelAnimationFrame(update);
      URL.revokeObjectURL(url);
    };
  }, [file]);

  async function chooseFile(next: File) {
    if (pending) return;
    const request = ++selection.current;
    setSubmitted(false);
    setPreview('');
    setFile(null);
    setFileError('');
    setReading(false);
    if (next.size === 0 || next.size > 10 * 1024 * 1024) {
      setFileError(next.size === 0 ? 'This file is empty. Choose another image.' : 'Choose an image no larger than 10 MB.');
      return;
    }
    setReading(true);
    try {
      const header = new Uint8Array(await next.slice(0, 8).arrayBuffer());
      if (request !== selection.current) return;
      const png = header.length === 8 && [137, 80, 78, 71, 13, 10, 26, 10].every((byte, i) => header[i] === byte);
      const jpeg = header[0] === 255 && header[1] === 216 && header[2] === 255;
      if (!png && !jpeg) {
        setFileError('This file is not a JPEG or PNG. Export it as one of those formats and try again.');
        return;
      }
      const type = png ? 'image/png' : 'image/jpeg';
      setFile(next.type === type ? next : new File([next], next.name, { type, lastModified: next.lastModified }));
    } catch {
      if (request === selection.current) setFileError('Could not read this file. Choose it again or try another image.');
    } finally {
      if (request === selection.current) setReading(false);
    }
  }

  return (
    <form className="upload-panel" aria-labelledby="upload-heading" aria-describedby="upload-note" onSubmit={(event) => {
      event.preventDefault();
      if (file && !pending && !reading) {
        setSubmitted(true);
        onAnalyze(file, purpose);
      }
    }}>
      <h2 id="upload-heading" className="sr-only" tabIndex={-1}>Upload an image</h2>
      <div className="dropzone" data-dragging={dragging} onDragOver={(event) => {
        event.preventDefault();
        if (!pending) setDragging(true);
      }} onDragLeave={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setDragging(false);
      }} onDrop={(event) => {
        event.preventDefault();
        setDragging(false);
        const dropped = event.dataTransfer.files[0];
        if (dropped) void chooseFile(dropped);
      }}>
        {preview && file ? (
          <Image unoptimized src={preview} alt="Selected image preview" width={240} height={120} className="upload-preview" />
        ) : (
          <span className="upload-icon" aria-hidden="true">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><path d="M12 16V4m-4 4 4-4 4 4M5 15v4a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-4" /></svg>
          </span>
        )}
        <label className="dropzone-label" htmlFor="investigation-file">{file ? 'Image selected' : 'Select an image or drop it here'}</label>
        <p id="file-constraints" className="file-constraints">JPEG or PNG · Up to 10 MB</p>
        <input id="investigation-file" className="file-input" type="file"
          accept=".jpg,.jpeg,.png,image/jpeg,image/png"
          aria-describedby="file-constraints"
          disabled={pending}
          onClick={(event) => { event.currentTarget.value = ''; }}
          onChange={(event) => {
            const chosen = event.currentTarget.files?.[0];
            if (chosen) void chooseFile(chosen);
          }} />
        {file && <p className="file-hint" aria-live="polite">Ready to analyze: {file.name}</p>}
      </div>

      <label className="purpose" htmlFor="investigation-purpose">
        <span>What are you checking?</span>
        <select id="investigation-purpose" value={purpose} disabled={pending} onChange={(event) => setPurpose(event.target.value as InvestigationPurpose)}>
          {purposes.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select>
      </label>

      <div aria-live="polite" className="upload-status">
        {reading ? <p>Reading your file…</p> : pending && <p>Checking your image…</p>}
      </div>
      {(fileError || (submitted && error)) && <p role="alert" className="upload-error">{fileError || error}</p>}
      <button className="button button-primary analyze-button" type="submit" disabled={!file || pending || reading}>
        {pending ? 'Checking image…' : 'Analyze image'}
        <span aria-hidden="true">→</span>
      </button>
      <p id="upload-note" className="upload-note">No account needed. The uploaded file is discarded after analysis.</p>
    </form>
  );
}
